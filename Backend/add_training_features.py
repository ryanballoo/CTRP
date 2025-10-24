#!/usr/bin/env python
"""
Add ML training features to employees in ORG-9E12E50C0B
"""

import importlib.util
import os
import sys
import random
from datetime import datetime

# Load mongoConnection.py
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "database", "models", "mongoConnection.py"))
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule
spec.loader.exec_module(mongoModule)
db = mongoModule.db

collection = db["users"]

# Target organization and role
target_org = "ORG-9E12E50C0B"
target_role = "EMPLOYEE"

# Find employees in the target organization
employees = list(collection.find({
    "organizationID": target_org,
    "role": target_role
}))

print(f"Found {len(employees)} employees in {target_org}")

# Add training features to employees only
for user in employees:
    features = {
        "failed_simulations": random.randint(0, 10),
        "total_simulations": random.randint(5, 20),
        "avg_response_time": round(random.uniform(5.0, 20.0), 2),
        "total_sessions": random.randint(5, 30),
        "avg_sessions_per_week": round(random.uniform(2.0, 10.0), 2),
        "avg_session_duration": round(random.uniform(5.0, 45.0), 2),
        "login_consistency": round(random.uniform(0.4, 1.0), 2),
        "missed_trainings": random.randint(0, 3),
        "feedback_participation_rate": round(random.uniform(0.0, 1.0), 2),
        "days_since_training": random.randint(1, 60),
        "click_through_rate": round(random.uniform(0.1, 0.9), 2),
        "no_of_failed_quizzes": random.randint(0, 4),
        "no_of_quizzes_passed": random.randint(1, 10),
        "is_high_risk": random.choice([0, 1])  # label for training
    }
    
    collection.update_one({"_id": user["_id"]}, {"$set": features})
    print(f"Updated: {user.get('email', 'Unknown email')}")

print(f"✅ {len(employees)} employees in {target_org} updated with training features!")