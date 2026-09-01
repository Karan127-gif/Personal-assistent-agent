from dotenv import load_dotenv
load_dotenv()

import threading
import time
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel

from agent.orchestrator import chat_with_agent
from integrations.reminder_tool import get_due_reminders_all_users, mark_reminder_done, list_reminders_raw_for_user
from integrations.gmail_tool import send_reminder_email_for_user, get_recent_emails_raw_for_user
from integrations.calendar_tool import get_calendar_events_raw_for_user
from auth.user_db import get_or_create_user, get_user_by_id, get_credits, deduct_credit
from auth.jwt_handler import create_access_token, verify_access_token
from auth.google_login import get_google_login_url, exchange_code_for_tokens, get_user_info
from auth.user_credentials import build_credentials_for_user

app = FastAPI()

class ChatRequest(BaseModel):
    message: str


def get_current_user(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Login zaroori hai.")
    token = authorization.replace("Bearer ", "")
    payload = verify_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Session expire ho gaya.")
    return payload


@app.get("/api/auth/google/login")
def google_login():
    return RedirectResponse(get_google_login_url())


@app.get("/api/auth/google/callback")
def google_callback(code: str):
    tokens = exchange_code_for_tokens(code)
    user_info = get_user_info(tokens["access_token"])
    user_id = get_or_create_user(
        google_id=user_info["sub"], email=user_info["email"], name=user_info.get("name", ""), tokens=tokens
    )
    jwt_token = create_access_token(user_id, user_info["email"])
    return RedirectResponse(f"/static/auth-success.html?token={jwt_token}")


@app.post("/api/chat")
def chat(req: ChatRequest, user=Depends(get_current_user)):
    if not deduct_credit(user["user_id"]):
        raise HTTPException(status_code=429, detail="Aapke credits khatam ho gaye hain.")
    credentials = build_credentials_for_user(user["user_id"])
    reply = chat_with_agent(req.message, user["user_id"], credentials)
    remaining = get_credits(user["user_id"])
    return {"reply": reply, "credits_remaining": remaining}


@app.get("/api/credits")
def credits(user=Depends(get_current_user)):
    return {"credits": get_credits(user["user_id"])}


@app.get("/api/calendar")
def get_calendar(user=Depends(get_current_user)):
    credentials = build_credentials_for_user(user["user_id"])
    return {"events": get_calendar_events_raw_for_user(credentials)}


@app.get("/api/emails")
def get_emails(user=Depends(get_current_user)):
    credentials = build_credentials_for_user(user["user_id"])
    return {"emails": get_recent_emails_raw_for_user(credentials)}


@app.get("/api/reminders")
def get_reminders(user=Depends(get_current_user)):
    return {"reminders": list_reminders_raw_for_user(user["user_id"])}


@app.get("/")
def serve_dashboard():
    return FileResponse("static/index.html")

app.mount("/static", StaticFiles(directory="static"), name="static")


def reminder_background_loop():
    while True:
        try:
            due = get_due_reminders_all_users()
            for reminder_id, user_id, message, remind_time in due:
                user = get_user_by_id(user_id)
                if not user:
                    continue
                credentials = build_credentials_for_user(user_id)
                success = send_reminder_email_for_user(
                    credentials, to_email=user["email"],
                    subject=f"⏰ Reminder: {message}",
                    message=f"Yeh reminder tha: {message}\nScheduled time: {remind_time}"
                )
                if success:
                    mark_reminder_done(reminder_id)
        except Exception as e:
            print(f"⚠️ Background loop error: {str(e)}")
        time.sleep(60)


@app.on_event("startup")
def start_background_thread():
    threading.Thread(target=reminder_background_loop, daemon=True).start()