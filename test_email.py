from dotenv import load_dotenv
load_dotenv()

from integrations.gmail_tool import send_reminder_email

result = send_reminder_email(
    to_email="karanpatil1276@gmail.com",
    subject="Test Reminder",
    message="Yeh ek test email hai"
)

print("Result:", result)