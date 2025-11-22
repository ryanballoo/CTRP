#!/usr/bin/env python
"""
Test notification API directly
"""
import os
import sys
import django

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()

from database.models.mongoConnection import db

def test_notification_query():
    """Test the exact query the API uses"""
    
    # Employee user ID from our test
    user_id = "USR-D0C6579F625E"  # john.smith@yellowstone.com
    org_id = "ORG-A157A4CE1DA2-20241217"
    
    print(f"Testing query for userID: {user_id}, orgID: {org_id}")
    
    # Test the exact query from notifications API
    notifications = list(db["notifications"].find(
        {"userID": user_id, "organizationID": org_id},
        {"_id": 0}
    ).sort("timestamp", -1).limit(50))
    
    print(f"Found {len(notifications)} notifications")
    
    for notif in notifications:
        print(f"- {notif.get('type')}: {notif.get('title')}")
    
    # Check what's actually in the database for this user
    all_user_notifs = list(db["notifications"].find({"userID": user_id}))
    print(f"\nAll notifications for user {user_id}: {len(all_user_notifs)}")
    
    for notif in all_user_notifs:
        print(f"- UserID: {notif.get('userID')}, OrgID: {notif.get('organizationID')}, Type: {notif.get('type')}")
    
    # Check user's organization ID
    user = db["users"].find_one({"userID": user_id})
    if user:
        print(f"\nUser's organizationID: {user.get('organizationID')}")
    else:
        print(f"\nUser {user_id} not found!")

if __name__ == "__main__":
    test_notification_query()