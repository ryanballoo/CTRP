#!/usr/bin/env python3
"""
Fix missing fields in existing user_analytics collection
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

def fix_existing_analytics():
    """Add missing fields to existing user_analytics records"""
    
    print("Fixing missing fields in user_analytics collection...")
    
    # Get all records from user_analytics
    records = list(db["user_analytics"].find({}))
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
            if total_duration > 0:
                avg_duration = total_duration / total_sessions if total_sessions > 0 else 0
            else:
                # Estimate based on sessions (assume 8 minutes per session average)
                avg_duration = 8.0 if total_sessions > 0 else 0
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
                avg_response_time = 2.5  # Default 2.5 minutes if no quiz data
            
            updates["avg_response_time"] = avg_response_time
            print(f"  Added avg_response_time: {avg_response_time}")
        
        # Add total_session_duration if missing
        if "total_session_duration" not in record:
            # Calculate based on sessions and avg duration
            total_sessions = record.get("total_sessions", 0)
            avg_duration = updates.get("avg_session_duration", 8.0)
            estimated_total = total_sessions * avg_duration
            updates["total_session_duration"] = estimated_total
            print(f"  Added total_session_duration: {estimated_total}")
        
        # Update the record if we have changes
        if updates:
            db["user_analytics"].update_one(
                {"userID": user_id},
                {"$set": updates}
            )
            print(f"  Updated {len(updates)} fields for user {user_id}")
        else:
            print(f"  No updates needed for user {user_id}")
    
    print("All records updated!")
    
    # Show updated records
    print("\nUpdated records:")
    updated_records = list(db["user_analytics"].find({}))
    for record in updated_records:
        user_id = record.get("userID")
        total_sessions = record.get("total_sessions", 0)
        avg_duration = record.get("avg_session_duration", 0)
        avg_response = record.get("avg_response_time", 0)
        click_rate = record.get("click_through_rate", 0)
        consistency = record.get("login_consistency", 0)
        avg_per_week = record.get("avg_sessions_per_week", 0)
        
        print(f"User {user_id}:")
        print(f"  total_sessions: {total_sessions}")
        print(f"  login_consistency: {consistency}")
        print(f"  click_through_rate: {click_rate}")
        print(f"  avg_sessions_per_week: {avg_per_week}")
        print(f"  avg_session_duration: {avg_duration}")
        print(f"  avg_response_time: {avg_response}")
        print()

if __name__ == "__main__":
    fix_existing_analytics()