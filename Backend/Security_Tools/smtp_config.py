import os
import smtplib
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# Mailjet SMTP Configuration
MAILJET_SMTP_SERVER = os.getenv("MAILJET_SMTP_SERVER")
MAILJET_SMTP_PORT = int(os.getenv("MAILJET_SMTP_PORT", 587))
MAILJET_API_KEY = os.getenv("MAILJET_API_KEY")
MAILJET_SECRET_KEY = os.getenv("MAILJET_SECRET_KEY")
DEFAULT_SENDER = os.getenv("DEFAULT_SENDER")

def test_mailjet_connection():
    """Simple test to verify Mailjet SMTP connectivity."""
    try:
        print("🔌 Connecting to Mailjet SMTP server...")
        server = smtplib.SMTP(MAILJET_SMTP_SERVER, MAILJET_SMTP_PORT)
        server.starttls()
        server.login(MAILJET_API_KEY, MAILJET_SECRET_KEY)
        print("✅ Connection successful! Mailjet SMTP credentials verified.")
        server.quit()
    except Exception as e:
        print("❌ Connection failed:", e)

# Optional: run test if this file is executed directly
if __name__ == "__main__":
    test_mailjet_connection()
