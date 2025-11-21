"""
Email Tracking Risk Integration Signals - MONGODB MIGRATION COMPLETE

Django signals have been REMOVED as EmailTracking model has been migrated to MongoDB.
Risk integration is now handled through MongoDB events and the EmailTrackingMongo class.

MIGRATION NOTES:
- Django EmailTracking signals removed
- Risk integration moved to MongoDB event handling
- Use EmailTrackingMongo.record_event() for risk updates
- Risk scoring now triggered via MongoDB aggregation pipelines

For risk integration with MongoDB email tracking:
1. Use EmailTrackingMongo.record_event() to trigger risk updates
2. Risk scoring pipeline processes MongoDB events
3. No Django signals needed for MongoDB collections
"""

import logging
from django.db.models.signals import post_save
from django.dispatch import receiver

# Import only the new migration log model
from .models import DatabaseMigrationLog

logger = logging.getLogger(__name__)

@receiver(post_save, sender=DatabaseMigrationLog)
def migration_log_handler(sender, instance, created, **kwargs):
    """
    Handle migration log entries for audit purposes
    """
    if created:
        logger.info(f"Migration logged: {instance.migration_name} - {instance.records_migrated} records migrated from {instance.source_system} to {instance.target_system}")

# MongoDB Risk Integration
# Note: Risk updates for email tracking are now handled in EmailTrackingMongo class
# See: database/models/email_tracking/email_tracking.py for MongoDB risk integration