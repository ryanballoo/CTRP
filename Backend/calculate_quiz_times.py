#!/usr/bin/env python3
"""
Calculate avg_response_time from existing quiz_results collection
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

def calculate_quiz_times():
    """Calculate avg_response_time from quiz_results collection"""
    
    print("Calculating quiz response times from quiz_results...")
    
    # Get all users with analytics
    users_with_analytics = list(db["user_analytics"].find({}))
    print(f"Found {len(users_with_analytics)} users with analytics")
    
    for analytics in users_with_analytics:
        user_id = analytics.get("userID")
        print(f"\nProcessing user: {user_id}")
        
        # Get all quiz results for this user
        quiz_results = list(db["quiz_results"].find({"userID": user_id}))
        print(f"  Found {len(quiz_results)} quiz results")
        
        if quiz_results:
            total_time = 0
            valid_results = 0
            
            for result in quiz_results:
                completion_time = result.get("completionTime", 0)
                if completion_time > 0:
                    total_time += completion_time
                    valid_results += 1
                    print(f"    Quiz: {result.get('moduleTitle', 'Unknown')} - {completion_time} seconds")
            
            if valid_results > 0:
                avg_response_time_seconds = total_time / valid_results
                avg_response_time_minutes = avg_response_time_seconds / 60
                
                # Update user analytics
                db["user_analytics"].update_one(
                    {"userID": user_id},
                    {"$set": {"avg_response_time": avg_response_time_minutes}}
                )
                
                print(f"  Updated avg_response_time: {avg_response_time_minutes:.2f} minutes ({avg_response_time_seconds:.1f} seconds)")
            else:
                print(f"  No valid completion times found")
        else:
            print(f"  No quiz results found")
    
    print("\n" + "="*50)
    print("FINAL ANALYTICS WITH REAL QUIZ TIMES:")
    print("="*50)
    
    # Show updated analytics
    final_analytics = list(db["user_analytics"].find({}))
    for record in final_analytics:
        user_id = record.get("userID")
        total_sessions = record.get("total_sessions", 0)
        avg_duration = record.get("avg_session_duration", 0)
        avg_response = record.get("avg_response_time", 0)
        click_rate = record.get("click_through_rate", 0)
        consistency = record.get("login_consistency", 0)
        
        quiz_count = db["quiz_results"].count_documents({"userID": user_id})
        
        print(f"\nUser {user_id}:")
        print(f"  total_sessions: {total_sessions}")
        print(f"  login_consistency: {consistency}")
        print(f"  click_through_rate: {click_rate}")
        print(f"  avg_session_duration: {avg_duration:.2f} minutes")
        print(f"  avg_response_time: {avg_response:.2f} minutes (from {quiz_count} quizzes)")

if __name__ == "__main__":
    calculate_quiz_times()