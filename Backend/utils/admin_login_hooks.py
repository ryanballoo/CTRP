# from celery_tasks import calculate_organization_risks_task
from database.models.mongoConnection import db
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def trigger_risk_calculation_on_admin_login(user_id, organization_id):
    """Disabled - no longer triggers risk calculation on admin login"""
    return True