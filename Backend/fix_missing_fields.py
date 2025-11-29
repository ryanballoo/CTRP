#!/usr/bin/env python3
"""
Fix missing fields in user_activity_tracking collection
"""

import os
import sys
import django

# Add the Backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()

from database.models.mongoConnection import db

def fix_missing_fields():
    """Add missing fields to existing records"""
    
    print("Fixing missing fields in user_activity_tracking collection...")
    
    # Get all records from user_activity_tracking
    records = list(db["user_activity_tracking"].find({}))
    print(f"Found {len(records)} records to update")
    
    for record in records:
        user_id = record.get("userID")
        print(f"Updating user: {user_id}")
        
        updates = {}
        
        # Add avg_session_duration if missing
        if "avg_session_duration" not in record:
            # Calculate from total_session_duration if available
            total_duration = record.get("total_session_duration", 0)
            total_sessions = record.get("total_sessions", 1)
            avg_duration = total_duration / total_sessions if total_sessions > 0 else 0
            updates["avg_session_duration"] = avg_duration
            print(f"  Added avg_session_duration: {avg_duration}")
        
        # Add avg_response_time if missing
        if "avg_response_time" not in record:
            # Calculate from quiz_responses collection
            quiz_responses = list(db["quiz_responses"].find({"userID": user_id}))
            
            if quiz_responses:
                total_time = 0
                response_count = 0
                
                for response in quiz_responses:
                    time_taken = response.get("time_taken", 0)  # in seconds
                    if time_taken > 0:
                        total_time += time_taken
                        response_count += 1
                
                avg_response_time = (total_time / response_count / 60) if response_count > 0 else 0
            else:
                avg_response_time = 0
            
            updates["avg_response_time"] = avg_response_time
            print(f"  Added avg_response_time: {avg_response_time}")
        
        # Add total_session_duration if missing
        if "total_session_duration" not in record:
            # Estimate based on sessions (assume 10 minutes per session average)
            total_sessions = record.get("total_sessions", 0)
            estimated_total = total_sessions * 10  # 10 minutes per session
            updates["total_session_duration"] = estimated_total
            print(f"  Added total_session_duration: {estimated_total}")
        
        # Update the record if we have changes
        if updates:
            db["user_activity_tracking"].update_one(
                {"userID": user_id},
                {"$set": updates}
            )
            print(f"  Updated {len(updates)} fields for user {user_id}")
        else:
            print(f"  No updates needed for user {user_id}")
    
    print("All records updated!")
    
    # Show updated records
    print("\nUpdated records:")
    updated_records = list(db["user_activity_tracking"].find({}))
    for record in updated_records:
        user_id = record.get("userID")
        total_sessions = record.get("total_sessions", 0)
        avg_duration = record.get("avg_session_duration", 0)
        avg_response = record.get("avg_response_time", 0)
        click_rate = record.get("click_through_rate", 0)
        consistency = record.get("login_consistency", 0)
        
        print(f"User {user_id}:")
        print(f"  total_sessions: {total_sessions}")
        print(f"  avg_session_duration: {avg_duration}")
        print(f"  avg_response_time: {avg_response}")
        print(f"  click_through_rate: {click_rate}")
        print(f"  login_consistency: {consistency}")
        print()

if __name__ == "__main__":
    fix_missing_fields()