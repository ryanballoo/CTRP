"""
email_service.py
Reusable Mailjet SMTP email sender for CTRP Project
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from dotenv import load_dotenv
import os
import logging

# Load environment variables
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

# Read SMTP credentials from environment
SMTP_SERVER = os.getenv("MAILJET_SMTP_SERVER")
SMTP_PORT = os.getenv("MAILJET_SMTP_PORT")
MAILJET_USER = os.getenv("MAILJET_API_KEY")
MAILJET_PASS = os.getenv("MAILJET_SECRET_KEY")
DEFAULT_SENDER = "no-reply@cybernest.ai"   # You can change this later

def send_email(recipient, subject, body, attachments=None):
    """
    Send an email using Mailjet SMTP relay.
    """
    try:
        # Create email container
        msg = MIMEMultipart()
        msg["From"] = DEFAULT_SENDER
        msg["To"] = recipient
        msg["Subject"] = subject

        # Attach body text (HTML or plain text)
        msg.attach(MIMEText(body, "html"))

        # Attach any provided files
        if attachments:
            for file_path in attachments:
                with open(file_path, "rb") as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(file_path))
                part["Content-Disposition"] = f'attachment; filename="{os.path.basename(file_path)}"'
                msg.attach(part)

        # Connect to Mailjet SMTP server
        with smtplib.SMTP(SMTP_SERVER, int(SMTP_PORT)) as server:
            server.starttls()  # Secure the connection
            server.login(MAILJET_USER, MAILJET_PASS)
            server.send_message(msg)

        logging.info(f"✅ Email successfully sent to {recipient}")

    except Exception as e:
        logging.error(f"❌ Failed to send email to {recipient}: {e}")
