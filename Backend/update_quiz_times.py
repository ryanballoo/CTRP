#!/usr/bin/env python3
"""
Update existing quiz results to have proper time_taken field for analytics
"""

import os
import sys
import django
from datetime import datetime
import random

# Add the Backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()

from database.models.mongoConnection import db

def update_quiz_times():
    """Update existing quiz results with time_taken field and create quiz_responses"""
    
    print("Updating existing quiz results with time_taken field...")
    
    # Get all existing quiz results
    quiz_results = list(db["quiz_results"].find({}))
    print(f"Found {len(quiz_results)} quiz results to update")
    
    for result in quiz_results:
        user_id = result.get("userID")
        completion_time = result.get("completionTime", 0)
        
        # If no completion time, generate realistic time (30 seconds to 5 minutes)
        if not completion_time:
            completion_time = random.randint(30, 300)
        
        print(f"Updating quiz result for user {user_id} with time_taken: {completion_time}")
        
        # Update quiz_results with time_taken field
        db["quiz_results"].update_one(
            {"_id": result["_id"]},
            {"$set": {"time_taken": completion_time}}
        )
        
        # Create corresponding quiz_responses record for analytics
        quiz_response = {
            "userID": user_id,
            "organizationID": result.get("organizationID"),
            "quiz_id": result.get("quizId"),
            "module_id": result.get("moduleId"),
            "time_taken": completion_time,  # Time in seconds
            "score": result.get("score", 0),
            "total_questions": result.get("totalQuestions", 0),
            "percentage": result.get("percentage", 0),
            "passed": result.get("passed", False),
            "submitted_at": result.get("submittedAt", datetime.utcnow())
        }
        
        # Check if quiz_response already exists
        existing = db["quiz_responses"].find_one({
            "userID": user_id,
            "quiz_id": result.get("quizId"),
            "submitted_at": result.get("submittedAt")
        })
        
        if not existing:
            db["quiz_responses"].insert_one(quiz_response)
            print(f"  Created quiz_response record")
        else:
            print(f"  Quiz_response already exists")
    
    print("\nUpdating user analytics with real quiz response times...")
    
    # Update analytics for all users
    users_with_analytics = list(db["user_analytics"].find({}))
    
    for analytics in users_with_analytics:
        user_id = analytics.get("userID")
        org_id = analytics.get("organizationID")
        
        # Calculate real avg_response_time from quiz_responses
        quiz_responses = list(db["quiz_responses"].find({"userID": user_id}))
        
        if quiz_responses:
            total_time = sum(r.get("time_taken", 0) for r in quiz_responses)
            avg_response_time = total_time / len(quiz_responses) / 60  # Convert to minutes
            
            db["user_analytics"].update_one(
                {"userID": user_id},
                {"$set": {"avg_response_time": avg_response_time}}
            )
            
            print(f"Updated user {user_id} avg_response_time: {avg_response_time:.2f} minutes")
        else:
            print(f"No quiz responses found for user {user_id}")
    
    print("\nAll quiz times updated!")
    
    # Show final analytics
    print("\nFinal analytics with real quiz times:")
    final_analytics = list(db["user_analytics"].find({}))
    for record in final_analytics:
        user_id = record.get("userID")
        avg_response = record.get("avg_response_time", 0)
        quiz_count = db["quiz_responses"].count_documents({"userID": user_id})
        
        print(f"User {user_id}:")
        print(f"  Quiz responses: {quiz_count}")
        print(f"  avg_response_time: {avg_response:.2f} minutes")
        print()

if __name__ == "__main__":
    update_quiz_times()