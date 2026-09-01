from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import base64
from email.mime.text import MIMEText

def summarize_emails_for_user(credentials, max_results: int = 5, only_unread: bool = True) -> str:
    try:
        service = build('gmail', 'v1', credentials=credentials)
        query = "is:unread" if only_unread else ""
        results = service.users().messages().list(userId='me', maxResults=max_results, q=query).execute()
        messages = results.get('messages', [])
        if not messages:
            return "Koi email nahi mila."

        email_data = []
        for msg in messages:
            msg_detail = service.users().messages().get(
                userId='me', id=msg['id'], format='metadata', metadataHeaders=['Subject', 'From']
            ).execute()
            headers = msg_detail['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
            snippet = msg_detail.get('snippet', '')
            email_data.append(f"From: {sender} | Subject: {subject} | Preview: {snippet}")
        return "\n".join(email_data)
    except HttpError as e:
        return f"Emails fetch nahi ho paye. Error: {e.reason}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"

def get_recent_emails_raw_for_user(credentials, max_results=10):
    try:
        service = build('gmail', 'v1', credentials=credentials)
        results = service.users().messages().list(userId='me', maxResults=max_results, q="is:unread").execute()
        messages = results.get('messages', [])
        email_list = []
        for msg in messages:
            msg_detail = service.users().messages().get(
                userId='me', id=msg['id'], format='metadata', metadataHeaders=['Subject', 'From']
            ).execute()
            headers = msg_detail['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
            email_list.append({"sender": sender, "subject": subject, "snippet": msg_detail.get('snippet', '')})
        return email_list
    except Exception:
        return []

def send_reminder_email_for_user(credentials, to_email: str, subject: str, message: str) -> bool:
    try:
        service = build('gmail', 'v1', credentials=credentials)
        mime_message = MIMEText(message)
        mime_message['to'] = to_email
        mime_message['subject'] = subject
        raw = base64.urlsafe_b64encode(mime_message.as_bytes()).decode()
        service.users().messages().send(userId='me', body={'raw': raw}).execute()
        return True
    except Exception as e:
        print(f"⚠️ Email fail: {str(e)}")
        return False