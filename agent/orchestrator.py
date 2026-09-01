from google import genai
from google.genai import types
from datetime import datetime
from integrations.calendar_tool import create_calendar_event_for_user
from integrations.gmail_tool import summarize_emails_for_user
from integrations.reminder_tool import set_reminder_for_user, list_reminders_raw_for_user
import os

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def chat_with_agent(user_message, user_id, credentials):
    if not user_message.strip():
        return "Kuch toh bolo bhai."

    today = datetime.now().strftime("%Y-%m-%d, %A")

    # Yeh chhote wrapper functions Gemini ko dikhte hain — inke andar hi
    # user_id/credentials already "fixed" hain, Gemini ko inki chinta nahi karni padti
    def create_calendar_event(summary: str, start_time: str, end_time: str) -> str:
        """Creates a new event on the user's Google Calendar.

        Args:
            summary: Title of the event
            start_time: Start time in ISO format
            end_time: End time in ISO format
        """
        return create_calendar_event_for_user(credentials, summary, start_time, end_time)

    def summarize_emails(max_results: int = 5, only_unread: bool = True) -> str:
        """Fetches and summarizes recent emails from Gmail.

        Args:
            max_results: Number of emails to fetch
            only_unread: Only unread emails if True
        """
        return summarize_emails_for_user(credentials, max_results, only_unread)

    def set_reminder(message: str, remind_time: str) -> str:
        """Saves a reminder.

        Args:
            message: What the reminder is about
            remind_time: ISO format datetime
        """
        return set_reminder_for_user(user_id, message, remind_time)

    def list_reminders(only_pending: bool = True) -> str:
        """Lists saved reminders."""
        rows = list_reminders_raw_for_user(user_id)
        if only_pending:
            rows = [r for r in rows if not r["is_done"]]
        if not rows:
            return "Koi reminder nahi mila."
        return "\n".join([f"- {r['message']} at {r['remind_time']}" for r in rows])

    try:
        response = client.models.generate_content(
            model="gemini-flash-lite-latest",
            contents=user_message,
            config=types.GenerateContentConfig(
                tools=[create_calendar_event, summarize_emails, set_reminder, list_reminders],
                system_instruction=f"Aaj ki date hai: {today}. 'kal', 'aaj', 'parso' jaise words isi date se calculate karo."
            )
        )
        return response.text
    except Exception as e:
        return f"Sorry bhai, kuch problem aa gayi: {str(e)}"