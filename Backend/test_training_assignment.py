#!/usr/bin/env python
"""
Test training assignment directly
"""
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()

from database.models.mongoConnection import db
from datetime import datetime, timezone

def test_training_assignment():
    """Test creating training assignment and notification directly"""
    
    # Test data
    user_id = "USR-D0C6579F625E"  # john.smith@yellowstone.com
    module_id = "1"
    module_title = "Cybersecurity Basics"
    organization_id = "ORG-A157A4CE1DA2-20241217"
    assigned_by = "USR-A157A4CE1DA2"
    
    try:
        # Create training assignment
        assignment = {
            "assignmentID": f"TRAIN-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{user_id}",
            "userID": user_id,
            "moduleId": module_id,
            "moduleTitle": module_title,
            "assignedBy": assigned_by,
            "assignedAt": datetime.now(timezone.utc),
            "status": "ASSIGNED",
            "organizationID": organization_id
        }
        
        result1 = db["training_assignments"].insert_one(assignment)
        print(f"Created training assignment: {result1.inserted_id}")
        
        # Create notification
        notification = {
            "notificationID": f"TRAINING-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{user_id}",
            "userID": user_id,
            "organizationID": organization_id,
            "type": "TRAINING",
            "title": "New Training Assignment",
            "message": f"You have been assigned: {module_title}",
            "timestamp": datetime.now(timezone.utc),
            "read": False,
            "priority": "MEDIUM",
            "metadata": {
                "moduleId": module_id,
                "moduleTitle": module_title,
                "assignmentID": assignment["assignmentID"],
                "assignedBy": assigned_by
            }
        }
        
        result2 = db["notifications"].insert_one(notification)
        print(f"Created notification: {result2.inserted_id}")
        
        # Verify
        notif_count = db["notifications"].count_documents({"userID": user_id, "type": "TRAINING"})
        print(f"Training notifications for user {user_id}: {notif_count}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_training_assignment()