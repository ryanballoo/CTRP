#!/usr/bin/env python
"""
Seed module performance data for quiz analytics
"""
import os
import sys
import random
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models.mongoConnection import db

# Collections
users_collection = db["users"]
quiz_results_collection = db["quiz_results"]

# Training modules (matching actual TRAINING_MODULES from training/views.py)
MODULES = [
    {"id": 1, "title": "Cybersecurity Basics"},
    {"id": 2, "title": "Phishing Awareness"},
    {"id": 3, "title": "Incident Response"},
    {"id": 4, "title": "Is this email phishing or legitimate?"},
    {"id": 5, "title": "Social Engineering Awareness"},
    {"id": 6, "title": "Password Security & Authentication"}
]

target_org = "ORG-542ABC3460"

# Get employees
employees = list(users_collection.find({
    "organizationID": target_org,
    "role": "EMPLOYEE"
}))

print(f"Creating quiz results for {len(employees)} employees across {len(MODULES)} modules")

for user in employees:
    user_id = user.get('userID')
    department = user.get('department', 'Unknown')
    name = f"{user.get('firstName', '')} {user.get('lastName', '')}".strip() or user_id
    risk_level = user.get('risk_level', 'MEDIUM')
    
    for module in MODULES:
        # Completion rate based on risk level
        completion_rate = 0.9 if risk_level == 'LOW' else 0.4 if risk_level == 'HIGH' else 0.7
        if random.random() < completion_rate:
            # Attempts based on risk level
            max_attempts = 3 if risk_level == 'HIGH' else 2 if risk_level == 'MEDIUM' else 1
            attempts = random.randint(1, max_attempts)
            
            for attempt in range(attempts):
                # Scores based on risk level
                if risk_level == 'LOW':
                    score_ranges = [(70, 100), (80, 100), (85, 100)]
                elif risk_level == 'HIGH':
                    score_ranges = [(20, 60), (30, 70), (40, 80)]
                else:
                    score_ranges = [(40, 85), (60, 95), (70, 100)]
                
                score_min, score_max = score_ranges[min(attempt, len(score_ranges)-1)]
                score = random.randint(score_min, score_max)
                
                passed = score >= 70
                
                # Create quiz result
                quiz_result = {
                    "userID": user_id,
                    "userName": name,
                    "department": department,
                    "organizationID": target_org,
                    "moduleId": str(module["id"]),  # Store as string to match API expectations
                    "moduleTitle": module["title"],
                    "percentage": score,
                    "passed": passed,
                    "submittedAt": datetime.utcnow() - timedelta(days=random.randint(1, 90)),
                    "attemptNumber": attempt + 1,
                    "completed": True
                }
                
                quiz_results_collection.insert_one(quiz_result)
    
    print(f"Created quiz results for {name}")

print(f"\nModule performance data seeded successfully!")
print(f"Quiz results created in quiz_results collection")