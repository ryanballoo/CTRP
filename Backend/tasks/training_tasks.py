from celery import shared_task
from database.models.training_metrics.training_metrics import (
    check_missed_trainings, 
    sync_metrics_to_user_collection,
    update_days_since_last_training
)
import logging

logger = logging.getLogger(__name__)

@shared_task
def check_missed_trainings_task():
    """Celery task to check for missed trainings (run every hour)"""
    try:
        logger.info("Starting missed trainings check...")
        check_missed_trainings()
        logger.info("Completed missed trainings check")
        return "Missed trainings check completed successfully"
    except Exception as e:
        logger.error(f"Error in missed trainings check: {e}")
        return f"Error: {str(e)}"

@shared_task
def sync_training_metrics_task():
    """Celery task to sync training metrics to users collection (run daily)"""
    try:
        logger.info("Starting training metrics sync...")
        sync_metrics_to_user_collection()
        logger.info("Completed training metrics sync")
        return "Training metrics sync completed successfully"
    except Exception as e:
        logger.error(f"Error in training metrics sync: {e}")
        return f"Error: {str(e)}"

@shared_task
def update_training_days_task():
    """Celery task to update days since last training (run daily)"""
    try:
        logger.info("Starting days since training update...")
        update_days_since_last_training()
        logger.info("Completed days since training update")
        return "Days since training update completed successfully"
    except Exception as e:
        logger.error(f"Error in days since training update: {e}")
        return f"Error: {str(e)}"