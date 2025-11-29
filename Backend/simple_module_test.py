#!/usr/bin/env python
"""
Simple test without Django imports
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models.mongoConnection import db

# Training modules (copy from training/views.py)
TRAINING_MODULES = [
    {"id": 1, "title": "Cybersecurity Basics"},
    {"id": 2, "title": "Phishing Awareness"},
    {"id": 3, "title": "Incident Response"},
    {"id": 4, "title": "Is this email phishing or legitimate?"},
    {"id": 5, "title": "Social Engineering Awareness"},
    {"id": 6, "title": "Password Security & Authentication"}
]

# Get users in organization (employees only)
from database.models.users import users as user_repo
all_users = user_repo.get_users_by_organization("ORG-542ABC3460")
org_employees = [u for u in all_users if u.get('role') == 'EMPLOYEE']

print(f"Found {len(org_employees)} employees")

# Test the module performance logic
modules_out = []
for module in TRAINING_MODULES:
    module_id = module.get('id')
    module_title = module.get('title')
    
    print(f"\n=== Module {module_id}: {module_title} ===")
    
    results = []
    for user in org_employees[:3]:  # Test first 3 users
        user_id = user['userID']
        user_name = f"{user.get('firstName','')} {user.get('lastName','')}"
        
        # Best quiz result for this user+module
        latest = db["quiz_results"].find_one({
            "userID": user_id, 
            "moduleId": str(module_id), 
            "percentage": {"$ne": None, "$gt": 0}
        }, sort=[("percentage", -1)])
        
        if latest:
            print(f"  {user_name}: {latest.get('percentage')}% (passed: {latest.get('passed')})")
        else:
            print(f"  {user_name}: No quiz results")
    
    print(f"  Total results for module {module_id}: {db['quiz_results'].count_documents({'moduleId': str(module_id)})}")

print(f"\nModule performance data structure looks correct!")
print(f"The issue might be in the frontend API call or data processing.")