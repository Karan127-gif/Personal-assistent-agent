from dotenv import load_dotenv
from google import genai
from google.genai import types
import os
from datetime import datetime
from test_calendar import get_credentials
from googleapiclient.discovery import build

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def create_calendar_event(summary: str, start_time: str, end_time: str) -> str:
    """Creates a new event on the user's Google Calendar.

    Args:
        summary: Title of the event
        start_time: Start time in ISO format (e.g. 2026-08-07T17:00:00)
        end_time: End time in ISO format
    """
    service = build('calendar', 'v3', credentials=get_credentials())
    event = {
        'summary': summary,
        'start': {'dateTime': start_time, 'timeZone': 'Asia/Kolkata'},
        'end': {'dateTime': end_time, 'timeZone': 'Asia/Kolkata'},
    }
    result = service.events().insert(calendarId='primary', body=event).execute()
    return f"Event created: {result.get('htmlLink')}"

def chat_with_agent(user_message):
    today = datetime.now().strftime("%Y-%m-%d, %A")
    
    response = client.models.generate_content(
        model="gemini-flash-lite-latest",
        contents=user_message,
        config=types.GenerateContentConfig(
            tools=[create_calendar_event],
            system_instruction=f"Aaj ki date hai: {today}. Jab user 'kal', 'aaj', 'parso' jaise relative dates bole, isi current date ko base bana ke calculate karo."
        )
    )
    return response.text

# 🔁 Interactive loop — jab tak user "exit" na bole
if __name__ == "__main__":
    print("🤖 Personal Assistant Agent shuru ho gaya! ('exit' likh ke band kar sakte ho)\n")
    while True:
        user_input = input("Tu: ")
        if user_input.lower() in ["exit", "quit", "bye"]:
            print("🤖 Bye bhai, phir milte hain!")
            break
        reply = chat_with_agent(user_input)
        print(f"🤖 Agent: {reply}\n")