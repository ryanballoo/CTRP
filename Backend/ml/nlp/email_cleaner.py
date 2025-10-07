"""
Email Cleaner
Ensures safe, deployable simulation emails
"""

from datetime import datetime
import uuid

def clean_email(email: dict) -> dict:
    subject = email.get("subject", "").strip() or "Simulation Notice"
    body = email.get("body", "").strip() or "This is a training simulation."

    if "simulation" not in body.lower():
        body += "\n\n⚠️ This is a cybersecurity training simulation. Do not share externally."

    metadata = {
        "simulation_id": str(uuid.uuid4())[:12],
        "timestamp": datetime.utcnow().isoformat(),
        "safe_links": True,
        "tracking_enabled": True,
        "model_used": email.get("metadata", {}).get("model_used", "distilgpt2")
    }

    return {"subject": subject, "body": body, "metadata": metadata}

