#!/usr/bin/env python
"""
Seed user analytics data for the first 50 employees
"""
import os
import sys
import random
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models.mongoConnection import db

# Get first 50 employees
users_collection = db["users"]
employees = list(users_collection.find({
    "organizationID": "ORG-542ABC3460",
    "role": "EMPLOYEE"
}).limit(50))

print(f"Seeding analytics data for {len(employees)} employees")

for user in employees:
    user_id = user.get('userID')
    organization_id = user.get('organizationID')
    
    # Generate realistic analytics data
    total_sessions = random.randint(5, 50)
    avg_session_duration = random.randint(10, 120)  # 10-120 minutes
    login_consistency = random.randint(1, 7)  # days per week
    click_through_rate = random.randint(10, 100)  # page visits
    avg_response_time = random.randint(30, 300)  # seconds
    avg_sessions_per_week = round(total_sessions / 4, 1)  # assuming 4 weeks
    
    analytics_data = {
        "userID": user_id,
        "organizationID": organization_id,
        "total_sessions": total_sessions,
        "avg_session_duration": avg_session_duration,
        "login_consistency": login_consistency,
        "click_through_rate": click_through_rate,
        "avg_response_time": avg_response_time,
        "avg_sessions_per_week": avg_sessions_per_week,
        "total_session_duration": total_sessions * avg_session_duration,
        "last_login": datetime.utcnow() - timedelta(days=random.randint(0, 30)),
        "page_visits": [f"/dashboard", f"/training", f"/profile"],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    # Insert or update analytics data
    db["user_analytics"].update_one(
        {"userID": user_id},
        {"$set": analytics_data},
        upsert=True
    )
    
    print(f"Created analytics for {user.get('firstName', '')} {user.get('lastName', '')}")

print(f"\nUser analytics data seeded successfully!")
print(f"Analytics created in user_analytics collection")