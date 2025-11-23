#!/usr/bin/env python
"""
Initialize Training Metrics for Existing Users
This script creates training metrics records for all existing users
and syncs the current random data to the new metrics system.
"""

import sys
import os
from datetime import datetime

# Add the Backend directory to Python path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(backend_dir)

from database.models.mongoConnection import db
from database.models.training_metrics.training_metrics import (
    init_training_metrics_collection,
    get_or_create_metrics,
    sync_metrics_to_user_collection
)

def initialize_metrics_for_existing_users():
    """Initialize training metrics for all existing users"""
    print("🚀 Starting training metrics initialization...")
    
    # Initialize the collection
    init_training_metrics_collection()
    print("✅ Training metrics collection initialized")
    
    # Get all users
    users = list(db["users"].find({}))
    print(f"📊 Found {len(users)} users to process")
    
    processed = 0
    for user in users:
        user_id = user.get("userID")
        org_id = user.get("organizationID")
        
        if not user_id or not org_id:
            print(f"⚠️ Skipping user with missing userID or organizationID: {user}")
            continue
        
        # Create metrics record with current user data
        now = datetime.utcnow()
        
        # Use existing random data from user document
        metrics_data = {
            "userID": user_id,
            "organizationID": org_id,
            "missed_trainings": user.get("missed_trainings", 0),
            "days_since_last_training": user.get("days_since_training", 0),
            "no_of_failed_quizzes": user.get("no_of_failed_quizzes", 0),
            "no_of_quizzes_passed": user.get("no_of_quizzes_passed", 0),
            "total_quiz_attempts": user.get("no_of_failed_quizzes", 0) + user.get("no_of_quizzes_passed", 0),
            "avg_quiz_completion_time": 1.0 / user.get("click_through_rate", 0.001) if user.get("click_through_rate", 0) > 0 else 120.0,
            "last_training_assigned": None,
            "last_quiz_completed": None,
            "created_at": now,
            "updated_at": now
        }
        
        try:
            # Insert or update metrics
            db["training_metrics"].update_one(
                {"userID": user_id},
                {"$set": metrics_data},
                upsert=True
            )
            processed += 1
            print(f"✅ Processed user {user_id}")
            
        except Exception as e:
            print(f"❌ Error processing user {user_id}: {e}")
    
    print(f"🎉 Successfully processed {processed} users")
    
    # Sync metrics back to users collection to ensure consistency
    print("🔄 Syncing metrics to users collection...")
    sync_metrics_to_user_collection()
    print("✅ Sync completed")

def create_sample_training_assignments():
    """Create some sample training assignments for testing"""
    print("📚 Creating sample training assignments...")
    
    # Get a few users for testing
    users = list(db["users"].find({}).limit(5))
    
    for i, user in enumerate(users):
        user_id = user.get("userID")
        org_id = user.get("organizationID")
        
        if not user_id or not org_id:
            continue
        
        # Create a training assignment
        assignment = {
            "assignmentID": f"SAMPLE-TRAIN-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{i}",
            "userID": user_id,
            "moduleId": f"module-{(i % 3) + 1}",
            "moduleTitle": ["Cybersecurity Basics", "Phishing Awareness", "Incident Response"][i % 3],
            "assignedBy": "ADMIN-SAMPLE",
            "assignedAt": datetime.utcnow(),
            "dueDate": None,
            "status": "ASSIGNED",
            "organizationID": org_id
        }
        
        try:
            db["training_assignments"].insert_one(assignment)
            print(f"✅ Created sample assignment for user {user_id}")
        except Exception as e:
            print(f"❌ Error creating assignment for user {user_id}: {e}")

if __name__ == "__main__":
    print("🎯 Training Metrics Initialization Script")
    print("=" * 50)
    
    try:
        # Initialize metrics for existing users
        initialize_metrics_for_existing_users()
        
        # Create sample assignments (optional)
        create_sample = input("\n📚 Create sample training assignments? (y/N): ").lower().strip()
        if create_sample == 'y':
            create_sample_training_assignments()
        
        print("\n🎉 Training metrics initialization completed successfully!")
        print("\nNext steps:")
        print("1. Start the Celery worker and beat scheduler")
        print("2. Test quiz submissions using the new API endpoints")
        print("3. Monitor the training metrics updates")
        
    except Exception as e:
        print(f"\n❌ Error during initialization: {e}")
        sys.exit(1)