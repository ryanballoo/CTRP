"""
Feedback Loop
============

Captures admin feedback on generated emails for model improvement
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional
from database.mongoConnection import db

logger = logging.getLogger(__name__)

class FeedbackRecorder:
    """Record and manage admin feedback on generated emails"""
    
    def __init__(self):
        self.collection_name = "nlp_feedback"
        self.db = db
        self._init_collection()
    
    def _init_collection(self):
        """Initialize feedback collection with validation"""
        if self.db is None:
            logger.warning("MongoDB connection not available for feedback collection")
            return
        
        if self.collection_name not in self.db.list_collection_names():
            validator = {
                "$jsonSchema": {
                    "bsonType": "object",
                    "required": ["email_id", "admin_id", "action", "timestamp"],
                    "properties": {
                        "email_id": {"bsonType": "string", "description": "Generated email identifier"},
                        "admin_id": {"bsonType": "string", "description": "Admin who provided feedback"},
                        "action": {"enum": ["APPROVED", "EDITED", "REJECTED"], "description": "Admin action taken"},
                        "original_email": {"bsonType": "object", "description": "Original generated email"},
                        "edited_email": {"bsonType": "object", "description": "Admin-edited version"},
                        "comments": {"bsonType": "string", "description": "Admin comments"},
                        "timestamp": {"bsonType": "date", "description": "Feedback timestamp"},
                        "simulation_params": {"bsonType": "object", "description": "Generation parameters"}
                    },
                    "additionalProperties": True
                }
            }
            self.db.create_collection(self.collection_name, validator=validator)
            
            # Create indexes
            collection = self.db[self.collection_name]
            collection.create_index("email_id", name="ix_email_id")
            collection.create_index("admin_id", name="ix_admin_id")
            collection.create_index("action", name="ix_action")
            collection.create_index("timestamp", name="ix_timestamp")
    
    def record_feedback(self, 
                       email_id: str,
                       admin_id: str, 
                       action: str,
                       original_email: Dict,
                       edited_email: Optional[Dict] = None,
                       comments: str = "",
                       simulation_params: Optional[Dict] = None) -> str:
        """Record admin feedback on generated email"""
        
        if self.db is None:
            logger.error("Cannot record feedback: MongoDB connection not available")
            return None
        
        feedback_doc = {
            "email_id": email_id,
            "admin_id": admin_id,
            "action": action.upper(),
            "original_email": original_email,
            "edited_email": edited_email,
            "comments": comments,
            "timestamp": datetime.utcnow(),
            "simulation_params": simulation_params or {}
        }
        
        try:
            result = self.db[self.collection_name].insert_one(feedback_doc)
            logger.info(f"Recorded feedback for email {email_id}: {action}")
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Failed to record feedback: {e}")
            return None
    
    def get_feedback_by_email(self, email_id: str) -> List[Dict]:
        """Get all feedback for a specific email"""
        if self.db is None:
            return []
        
        try:
            return list(self.db[self.collection_name].find(
                {"email_id": email_id}, 
                {"_id": 0}
            ).sort("timestamp", -1))
        except Exception as e:
            logger.error(f"Failed to get feedback for email {email_id}: {e}")
            return []
    
    def get_admin_feedback_stats(self, admin_id: str, days_back: int = 30) -> Dict:
        """Get feedback statistics for an admin"""
        if self.db is None:
            return {}
        
        try:
            from datetime import timedelta
            cutoff_date = datetime.utcnow() - timedelta(days=days_back)
            
            pipeline = [
                {"$match": {
                    "admin_id": admin_id,
                    "timestamp": {"$gte": cutoff_date}
                }},
                {"$group": {
                    "_id": "$action",
                    "count": {"$sum": 1}
                }}
            ]
            
            results = list(self.db[self.collection_name].aggregate(pipeline))
            
            stats = {"APPROVED": 0, "EDITED": 0, "REJECTED": 0}
            for result in results:
                stats[result["_id"]] = result["count"]
            
            total = sum(stats.values())
            if total > 0:
                stats["approval_rate"] = stats["APPROVED"] / total
                stats["edit_rate"] = stats["EDITED"] / total
                stats["rejection_rate"] = stats["REJECTED"] / total
            
            stats["total_reviews"] = total
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get admin stats: {e}")
            return {}
    
    def get_model_performance_data(self, days_back: int = 30) -> Dict:
        """Get data for model performance analysis"""
        if self.db is None:
            return {}
        
        try:
            from datetime import timedelta
            cutoff_date = datetime.utcnow() - timedelta(days=days_back)
            
            # Get approval rates by department and difficulty
            pipeline = [
                {"$match": {"timestamp": {"$gte": cutoff_date}}},
                {"$group": {
                    "_id": {
                        "department": "$simulation_params.department",
                        "difficulty": "$simulation_params.difficulty",
                        "action": "$action"
                    },
                    "count": {"$sum": 1}
                }},
                {"$group": {
                    "_id": {
                        "department": "$_id.department",
                        "difficulty": "$_id.difficulty"
                    },
                    "actions": {
                        "$push": {
                            "action": "$_id.action",
                            "count": "$count"
                        }
                    },
                    "total": {"$sum": "$count"}
                }}
            ]
            
            results = list(self.db[self.collection_name].aggregate(pipeline))
            
            performance_data = {}
            for result in results:
                key = f"{result['_id']['department']}_{result['_id']['difficulty']}"
                
                action_counts = {action['action']: action['count'] for action in result['actions']}
                total = result['total']
                
                performance_data[key] = {
                    'department': result['_id']['department'],
                    'difficulty': result['_id']['difficulty'],
                    'total_generated': total,
                    'approved': action_counts.get('APPROVED', 0),
                    'edited': action_counts.get('EDITED', 0),
                    'rejected': action_counts.get('REJECTED', 0),
                    'approval_rate': action_counts.get('APPROVED', 0) / total if total > 0 else 0
                }
            
            return performance_data
            
        except Exception as e:
            logger.error(f"Failed to get performance data: {e}")
            return {}
    
    def get_training_data_for_finetuning(self, min_approval_threshold: float = 0.8) -> List[Dict]:
        """Get high-quality approved emails for model fine-tuning"""
        if self.db is None:
            return []
        
        try:
            # Get approved emails with high confidence
            approved_emails = list(self.db[self.collection_name].find(
                {"action": "APPROVED"},
                {"_id": 0, "original_email": 1, "simulation_params": 1}
            ))
            
            training_data = []
            for email in approved_emails:
                if email.get('original_email') and email.get('simulation_params'):
                    training_data.append({
                        'input_params': email['simulation_params'],
                        'target_email': email['original_email'],
                        'quality_score': 1.0  # Approved emails get max quality
                    })
            
            return training_data
            
        except Exception as e:
            logger.error(f"Failed to get training data: {e}")
            return []

# Global feedback recorder instance
feedback_recorder = FeedbackRecorder()