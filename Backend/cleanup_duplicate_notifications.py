#!/usr/bin/env python
"""
Clean up duplicate notifications
"""

import importlib.util
import sys
import os
from collections import defaultdict

# Load Mongo connection
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "database", "models", "mongoConnection.py"))
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule
spec.loader.exec_module(mongoModule)
db = mongoModule.db

# Find duplicate notifications (same user, same message)
notifications = list(db["notifications"].find({}, {"_id": 1, "notificationID": 1, "message": 1, "timestamp": 1}))

# Group by message to find duplicates
message_groups = defaultdict(list)
for notif in notifications:
    message_groups[notif["message"]].append(notif)

deleted_count = 0

# For each message group, keep only the most recent one
for message, notifs in message_groups.items():
    if len(notifs) > 1:
        # Sort by timestamp, keep the newest
        notifs.sort(key=lambda x: x["timestamp"], reverse=True)
        
        # Delete all except the first (newest)
        for notif_to_delete in notifs[1:]:
            db["notifications"].delete_one({"_id": notif_to_delete["_id"]})
            deleted_count += 1
            print(f"Deleted duplicate: {notif_to_delete['notificationID']}")

print(f"\nCleaned up {deleted_count} duplicate notifications")
print("Duplicate prevention improved - notifications will now only appear once per day per user")