import importlib.util
import sys 
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List

# Path to mongoConnection.py
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "mongoConnection.py"))

# Load the python module 
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule 
spec.loader.exec_module(mongoModule)

# Get the database object from the mongoConnection code 
db = mongoModule.db 

# Collection name constant 
collectionName = "training_metrics"

def init_training_metrics_collection() -> None:
    """Initialize training metrics collection with proper schema"""
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["userID", "organizationID"],
                "properties": {
                    "userID": {"bsonType": "string"},
                    "organizationID": {"bsonType": "string"},
                    "missed_trainings": {"bsonType": "int", "minimum": 0},
                    "days_since_last_training": {"bsonType": "int", "minimum": 0},
                    "no_of_failed_quizzes": {"bsonType": "int", "minimum": 0},
                    "no_of_quizzes_passed": {"bsonType": "int", "minimum": 0},
                    "total_quiz_attempts": {"bsonType": "int", "minimum": 0},
                    "avg_quiz_completion_time": {"bsonType": "double", "minimum": 0},
                    "last_training_assigned": {"bsonType": ["date", "null"]},
                    "last_quiz_completed": {"bsonType": ["date", "null"]},
                    "created_at": {"bsonType": "date"},
                    "updated_at": {"bsonType": "date"}
                },
                "additionalProperties": False
            }
        }
        db.create_collection(collectionName, validator=validator)

# Initialize indexes
try:
    if db is not None:
        metrics = db[collectionName]
        metrics.create_index("userID", unique=True, name="ux_userID")
        metrics.create_index("organizationID", name="ix_organizationID")
        metrics.create_index("last_training_assigned", name="ix_last_training_assigned")
    else:
        metrics = None
except Exception as e:
    print(f"Warning: Could not create indexes for training_metrics collection: {e}")
    metrics = None

# CRUD Operations

def get_or_create_metrics(userID: str, organizationID: str) -> Dict[str, Any]:
    """Get existing metrics or create new ones for a user"""
    if db is None:
        return {}
    
    existing = db[collectionName].find_one({"userID": userID})
    if existing:
        return existing
    
    # Create new metrics record
    now = datetime.utcnow()
    new_metrics = {
        "userID": userID,
        "organizationID": organizationID,
        "missed_trainings": 0,
        "days_since_last_training": 0,
        "no_of_failed_quizzes": 0,
        "no_of_quizzes_passed": 0,
        "total_quiz_attempts": 0,
        "avg_quiz_completion_time": 0.0,
        "last_training_assigned": None,
        "last_quiz_completed": None,
        "created_at": now,
        "updated_at": now
    }
    
    try:
        db[collectionName].insert_one(new_metrics)
        return new_metrics
    except Exception as e:
        print(f"Error creating metrics for user {userID}: {e}")
        return {}

def update_training_assigned(userID: str, organizationID: str) -> bool:
    """Update metrics when a training is assigned to a user"""
    if db is None:
        return False
    
    now = datetime.utcnow()
    
    try:
        result = db[collectionName].update_one(
            {"userID": userID},
            {
                "$set": {
                    "last_training_assigned": now,
                    "updated_at": now
                },
                "$setOnInsert": {
                    "organizationID": organizationID,
                    "missed_trainings": 0,
                    "days_since_last_training": 0,
                    "no_of_failed_quizzes": 0,
                    "no_of_quizzes_passed": 0,
                    "total_quiz_attempts": 0,
                    "avg_quiz_completion_time": 0.0,
                    "last_quiz_completed": None,
                    "created_at": now
                }
            },
            upsert=True
        )
        return result.modified_count > 0 or result.upserted_id is not None
    except Exception as e:
        print(f"Error updating training assigned for user {userID}: {e}")
        return False

def update_quiz_result(userID: str, organizationID: str, passed: bool, completion_time_seconds: float) -> bool:
    """Update metrics when a user completes a quiz"""
    if db is None:
        return False
    
    now = datetime.utcnow()
    
    try:
        # Get current metrics to calculate new average
        current = get_or_create_metrics(userID, organizationID)
        
        # Calculate new average completion time
        total_attempts = current.get("total_quiz_attempts", 0)
        current_avg = current.get("avg_quiz_completion_time", 0.0)
        new_avg = ((current_avg * total_attempts) + completion_time_seconds) / (total_attempts + 1)
        
        # Prepare update fields
        update_fields = {
            "total_quiz_attempts": total_attempts + 1,
            "avg_quiz_completion_time": round(new_avg, 2),
            "last_quiz_completed": now,
            "updated_at": now
        }
        
        if passed:
            update_fields["no_of_quizzes_passed"] = current.get("no_of_quizzes_passed", 0) + 1
        else:
            update_fields["no_of_failed_quizzes"] = current.get("no_of_failed_quizzes", 0) + 1
        
        result = db[collectionName].update_one(
            {"userID": userID},
            {"$set": update_fields},
            upsert=True
        )
        return result.modified_count > 0 or result.upserted_id is not None
    except Exception as e:
        print(f"Error updating quiz result for user {userID}: {e}")
        return False

def increment_missed_training(userID: str) -> bool:
    """Increment missed training count for a user"""
    if db is None:
        return False
    
    try:
        result = db[collectionName].update_one(
            {"userID": userID},
            {
                "$inc": {"missed_trainings": 1},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
        return result.modified_count > 0
    except Exception as e:
        print(f"Error incrementing missed training for user {userID}: {e}")
        return False

def update_days_since_last_training():
    """Update days_since_last_training for all users (run daily)"""
    if db is None:
        return
    
    try:
        now = datetime.utcnow()
        
        # Update all users who have been assigned training
        cursor = db[collectionName].find({"last_training_assigned": {"$ne": None}})
        
        for user_metrics in cursor:
            last_assigned = user_metrics.get("last_training_assigned")
            if last_assigned:
                days_since = (now - last_assigned).days
                db[collectionName].update_one(
                    {"userID": user_metrics["userID"]},
                    {
                        "$set": {
                            "days_since_last_training": days_since,
                            "updated_at": now
                        }
                    }
                )
    except Exception as e:
        print(f"Error updating days since last training: {e}")

def check_missed_trainings():
    """Check for missed trainings (assignments older than 48 hours without completion)"""
    if db is None:
        return
    
    try:
        # Find training assignments older than 48 hours that are still "ASSIGNED"
        cutoff_time = datetime.utcnow() - timedelta(hours=48)
        
        missed_assignments = db["training_assignments"].find({
            "assignedAt": {"$lt": cutoff_time},
            "status": "ASSIGNED"
        })
        
        for assignment in missed_assignments:
            userID = assignment["userID"]
            
            # Mark assignment as missed
            db["training_assignments"].update_one(
                {"_id": assignment["_id"]},
                {"$set": {"status": "MISSED"}}
            )
            
            # Increment missed training count
            increment_missed_training(userID)
            
            print(f"Marked training as missed for user {userID}")
            
    except Exception as e:
        print(f"Error checking missed trainings: {e}")

def get_user_metrics(userID: str) -> Dict[str, Any]:
    """Get training metrics for a specific user"""
    if db is None:
        return {}
    
    try:
        metrics = db[collectionName].find_one({"userID": userID}, {"_id": 0})
        return metrics or {}
    except Exception as e:
        print(f"Error getting metrics for user {userID}: {e}")
        return {}

def sync_metrics_to_user_collection():
    """Sync training metrics to the main users collection"""
    if db is None:
        return
    
    try:
        # Update days_since_last_training first
        update_days_since_last_training()
        
        # Get all metrics
        all_metrics = db[collectionName].find({})
        
        for metrics in all_metrics:
            userID = metrics["userID"]
            
            # Calculate click_through_rate (inverse of avg completion time, normalized)
            avg_time = metrics.get("avg_quiz_completion_time", 0)
            if avg_time > 0:
                # Convert to a rate between 0 and 1 (faster = higher rate)
                # Assuming 300 seconds (5 minutes) is slow, 30 seconds is fast
                click_through_rate = max(0, min(1, (300 - avg_time) / 270))
            else:
                click_through_rate = 0
            
            # Update user document with real metrics
            update_data = {
                "missed_trainings": metrics.get("missed_trainings", 0),
                "days_since_training": metrics.get("days_since_last_training", 0),
                "click_through_rate": round(click_through_rate, 3),
                "no_of_failed_quizzes": metrics.get("no_of_failed_quizzes", 0),
                "no_of_quizzes_passed": metrics.get("no_of_quizzes_passed", 0)
            }
            
            db["users"].update_one(
                {"userID": userID},
                {"$set": update_data}
            )
        
        print("Synced training metrics to users collection")
        
    except Exception as e:
        print(f"Error syncing metrics to users collection: {e}")

# Initialize collection on import
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")
    
    init_training_metrics_collection()
    print("Training metrics collection ready with validator and indexes")