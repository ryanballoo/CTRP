from celery import shared_task
from database.models.mongoConnection import db
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@shared_task
def create_training_notification(user_id, module_id, module_title, organization_id, assigned_by):
    """Create training notification via Celery task"""
    try:
        notification = {
            "notificationID": f"TRAINING-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user_id}",
            "userID": user_id,
            "organizationID": organization_id,
            "type": "TRAINING",
            "title": "New Training Assignment",
            "message": f"You have been assigned: {module_title}",
            "timestamp": datetime.utcnow(),
            "read": False,
            "priority": "MEDIUM",
            "metadata": {
                "moduleId": module_id,
                "moduleTitle": module_title,
                "assignedBy": assigned_by
            }
        }
        
        result = db["notifications"].insert_one(notification)
        logger.info(f"Created training notification for user {user_id}: {result.inserted_id}")
        return str(result.inserted_id)
        
    except Exception as e:
        logger.error(f"Failed to create training notification: {e}")
        raise