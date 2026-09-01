import os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from auth.user_db import get_user_by_id, get_or_create_user

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

def build_credentials_for_user(user_id: int):
    user = get_user_by_id(user_id)
    if not user:
        return None

    tokens = user["google_tokens"]
    creds = Credentials(
        token=tokens.get("access_token"),
        refresh_token=tokens.get("refresh_token"),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=GOOGLE_CLIENT_ID,
        client_secret=GOOGLE_CLIENT_SECRET,
        scopes=tokens.get("scope", "").split()
    )

    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        get_or_create_user(
            google_id=user["google_id"], email=user["email"], name=user["name"],
            tokens={
                "access_token": creds.token,
                "refresh_token": creds.refresh_token,
                "scope": " ".join(creds.scopes) if creds.scopes else "",
                "token_type": "Bearer"
            }
        )

    return creds