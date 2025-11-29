#!/usr/bin/env python
"""
Manual training assignment script to test notifications
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models.mongoConnection import db
from celery_app import app
from celery_tasks import send_training_assignment_notification
from datetime import datetime

def assign_training_to_user(user_id, module_id, module_title, assigned_by="ADMIN-MANUAL"):
    """Manually assign training to a user and trigger notification"""
    
    # Create training assignment record
    assignment = {
        "assignmentID": f"ASSIGN-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user_id}-{module_id}",
        "userID": user_id,
        "moduleId": int(module_id),
        "moduleTitle": module_title,
        "assignedBy": assigned_by,
        "assignedAt": datetime.utcnow(),
        "status": "ASSIGNED",
        "dueDate": None
    }
    
    # Save assignment to database
    db["training_assignments"].update_one(
        {"userID": user_id, "moduleId": int(module_id)},
        {"$set": assignment},
        upsert=True
    )
    
    print(f"Training assignment created: {assignment['assignmentID']}")
    
    # Trigger notification task using the correct app
    result = app.send_task(
        'celery_tasks.send_training_assignment_notification',
        args=[user_id, module_id, module_title, assigned_by]
    )
    
    print(f"Notification task queued: {result.id}")
    
    # Wait for result
    try:
        task_result = result.get(timeout=10)
        print(f"Notification sent: {task_result}")
        return True
    except Exception as e:
        print(f"Notification failed: {e}")
        return False

def list_available_users():
    """List available users for assignment"""
    users = list(db["users"].find(
        {"organizationID": "ORG-542ABC3460", "role": "EMPLOYEE"},
        {"userID": 1, "firstName": 1, "lastName": 1, "email": 1}
    ).limit(10))
    
    print("\nAvailable users:")
    for i, user in enumerate(users, 1):
        name = f"{user.get('firstName', '')} {user.get('lastName', '')}".strip()
        print(f"{i}. {user['userID']} - {name} ({user.get('email', 'No email')})")
    
    return users

def list_training_modules():
    """List available training modules"""
    modules = [
        {"id": 1, "title": "Cybersecurity Basics"},
        {"id": 2, "title": "Phishing Awareness"},
        {"id": 3, "title": "Incident Response"},
        {"id": 4, "title": "Is this email phishing or legitimate?"},
        {"id": 5, "title": "Social Engineering Awareness"},
        {"id": 6, "title": "Password Security & Authentication"}
    ]
    
    print("\nAvailable training modules:")
    for module in modules:
        print(f"{module['id']}. {module['title']}")
    
    return modules

if __name__ == "__main__":
    print("Manual Training Assignment Tool\n")
    
    # List available options
    users = list_available_users()
    modules = list_training_modules()
    
    if not users:
        print("No users found in organization")
        sys.exit(1)
    
    print("\n" + "="*50)
    print("QUICK TEST: Assigning Phishing Awareness to first user")
    print("="*50)
    
    # Quick test - assign first module to first user
    test_user = users[0]
    test_module = modules[1]  # Phishing Awareness
    
    success = assign_training_to_user(
        test_user["userID"],
        test_module["id"],
        test_module["title"]
    )
    
    if success:
        print(f"\nSUCCESS! Training '{test_module['title']}' assigned to {test_user['userID']}")
        print("\nCheck your notifications in the frontend to see the alert!")
        
        # Show recent notifications
        print("\nRecent notifications in database:")
        recent_notifications = list(db["notifications"].find(
            {},
            {"_id": 0, "title": 1, "message": 1, "type": 1, "userID": 1}
        ).sort("timestamp", -1).limit(5))
        
        for notif in recent_notifications:
            print(f"  - {notif.get('title', 'No Title')} -> {notif.get('userID', 'Unknown User')}")
    else:
        print("\nFAILED! Check if Celery worker is running")
        print("Run: celery -A celery_tasks worker --loglevel=info --pool=solo")