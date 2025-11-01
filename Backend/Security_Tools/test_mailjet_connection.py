import smtplib
import os
from dotenv import load_dotenv
import logging

# Load environment variables
dotenv_path = os.path.join(os.path.dirname(__file__), "../Security_Tools/.env")
load_dotenv(dotenv_path=dotenv_path)

MAILJET_SMTP_SERVER = os.getenv("MAILJET_SMTP_SERVER")
MAILJET_SMTP_PORT = int(os.getenv("MAILJET_SMTP_PORT", 587))
MAILJET_API_KEY = os.getenv("MAILJET_API_KEY")
MAILJET_SECRET_KEY = os.getenv("MAILJET_SECRET_KEY")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')

def test_smtp_connection():
    try:
        logging.info(f"Attempting connection to {MAILJET_SMTP_SERVER}:{MAILJET_SMTP_PORT}...")
        # Connect to SMTP server
        server = smtplib.SMTP(MAILJET_SMTP_SERVER, MAILJET_SMTP_PORT, timeout=10)
        server.starttls()  # Upgrade to secure connection
        server.login(MAILJET_API_KEY, MAILJET_SECRET_KEY)  # Authenticate
        logging.info("✅ SMTP connection successful!")
        server.quit()
    except Exception as e:
        logging.error(f"❌ SMTP connection failed: {e}")

if __name__ == "__main__":
    test_smtp_connection()
