from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime

def create_calendar_event_for_user(credentials, summary: str, start_time: str, end_time: str) -> str:
    try:
        service = build('calendar', 'v3', credentials=credentials)
        event = {
            'summary': summary,
            'start': {'dateTime': start_time, 'timeZone': 'Asia/Kolkata'},
            'end': {'dateTime': end_time, 'timeZone': 'Asia/Kolkata'},
        }
        result = service.events().insert(calendarId='primary', body=event).execute()
        return f"Event created: {result.get('htmlLink')}"
    except HttpError as e:
        return f"Calendar event nahi ban paya. Error: {e.reason}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"

def get_calendar_events_raw_for_user(credentials, max_results=10):
    try:
        service = build('calendar', 'v3', credentials=credentials)
        events_result = service.events().list(
            calendarId='primary', maxResults=max_results,
            singleEvents=True, orderBy='startTime',
            timeMin=datetime.utcnow().isoformat() + 'Z'
        ).execute()
        events = events_result.get('items', [])
        return [
            {"summary": e.get('summary', 'No title'), "start": e['start'].get('dateTime', e['start'].get('date'))}
            for e in events
        ]
    except Exception:
        return []