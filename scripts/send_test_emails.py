"""
send_test_emails.py
───────────────────
Sends 4 test emails to yourself — one for each category —
so you can verify the full pipeline without waiting for real emails.

Requirements:
    pip install python-dotenv

Usage:
    python scripts/send_test_emails.py

Set these in your .env:
    TEST_EMAIL_ADDRESS=your@gmail.com
    GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx   (Gmail App Password, NOT your account password)
"""

import os
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


SENDER    = os.getenv("TEST_EMAIL_ADDRESS")
PASSWORD  = os.getenv("GMAIL_APP_PASSWORD")
RECIPIENT = SENDER  # Send to yourself


TEST_EMAILS = [
    {
        "subject": "[URGENT] Interview tomorrow at 10am — confirmation required",
        "body": (
            "Dear candidate,\n\n"
            "This is a reminder that your technical interview is scheduled for TOMORROW "
            "at 10:00 AM PKT. Please confirm your attendance by replying to this email "
            "within the next 2 hours. Failure to confirm may result in the slot being "
            "given to another candidate.\n\n"
            "The interview will be conducted over Google Meet. Please have your camera on.\n\n"
            "Best regards,\nHR Team, TechCorp"
        ),
    },
    {
        "subject": "Following up on our meeting last week",
        "body": (
            "Hi,\n\n"
            "I just wanted to follow up on our conversation from last Tuesday regarding "
            "the AI project proposal. Have you had a chance to review the document I sent?\n\n"
            "Let me know if you have any questions. Happy to jump on a call this week.\n\n"
            "Cheers,\nAhmed"
        ),
    },
    {
        "subject": "🎉 50% OFF everything — Today only!",
        "body": (
            "HUGE SALE HAPPENING NOW!\n\n"
            "Don't miss out on our BIGGEST SALE of the year. Use code SAVE50 at checkout "
            "for 50% off everything in our store. Limited time offer — expires at midnight!\n\n"
            "Shop now: https://totally-real-store.example.com\n\n"
            "To unsubscribe, click here."
        ),
    },
    {
        "subject": "Monthly newsletter: AI trends in June 2026",
        "body": (
            "Hello,\n\n"
            "Here is your monthly roundup of the most interesting developments in AI.\n\n"
            "1. Multi-agent systems are becoming mainstream in enterprise workflows.\n"
            "2. OpenAI released a new fine-tuning API for GPT-4o.\n"
            "3. Anthropic published new research on Constitutional AI.\n\n"
            "Read more on our blog. Have a great month!\n\n"
            "— The AI Weekly Team"
        ),
    },
]


def send_email(subject: str, body: str) -> bool:
    msg = MIMEMultipart()
    msg["From"]    = SENDER
    msg["To"]      = RECIPIENT
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER, PASSWORD)
            server.sendmail(SENDER, RECIPIENT, msg.as_string())
        return True
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return False


def main():
    if not SENDER or not PASSWORD:
        print("❌  Missing TEST_EMAIL_ADDRESS or GMAIL_APP_PASSWORD in .env")
        print("\nTo create a Gmail App Password:")
        print("  1. Go to myaccount.google.com → Security")
        print("  2. Enable 2-Step Verification if not already on")
        print("  3. Search 'App passwords' → Create one for Mail")
        print("  4. Copy the 16-char password to .env as GMAIL_APP_PASSWORD")
        return

    print(f"📧  Sending {len(TEST_EMAILS)} test emails to {RECIPIENT}...\n")
    for i, email in enumerate(TEST_EMAILS, 1):
        print(f"  [{i}/4] {email['subject'][:55]}...")
        ok = send_email(email["subject"], email["body"])
        if ok:
            print("        ✅ Sent")
        if i < len(TEST_EMAILS):
            time.sleep(2)  # Small delay between sends

    print(f"\n✅  Done! Check your inbox and watch the n8n dashboard at http://localhost:5678")
    print("   The workflow should pick up these emails within 1 minute.")


if __name__ == "__main__":
    main()