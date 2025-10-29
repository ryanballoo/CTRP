from email_service import send_email

send_email(
    recipient="your_test_email@example.com",
    subject="CTRP Phishing Simulation Test",
    body="<h3>This is a phishing simulation test email from CTRP.</h3><p>If you received this, SMTP is working!</p>"
)
