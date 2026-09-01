from dotenv import load_dotenv
load_dotenv()

import time
from integrations.reminder_tool import get_due_reminders, mark_reminder_done
from integrations.gmail_tool import send_reminder_email

YOUR_EMAIL = "yaha_apna_email_daal@gmail.com"  # apna email daal

def check_and_notify():
    due = get_due_reminders()
    for reminder_id, message, remind_time in due:
        print(f"🔔 Sending reminder email: {message}")
        send_reminder_email(
            to_email=YOUR_EMAIL,
            subject=f"⏰ Reminder: {message}",
            message=f"Yeh reminder tha: {message}\nScheduled time: {remind_time}"
        )
        mark_reminder_done(reminder_id)

if __name__ == "__main__":
    print("🔁 Reminder checker chalu ho gaya... (Ctrl+C se band karo)")
    while True:
        check_and_notify()
        time.sleep(60)  # har 60 second mein check karega