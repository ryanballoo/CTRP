# tracking/models.py
"""
Email Tracking Models - MONGODB MIGRATION COMPLETE

The EmailTracking Django model has been REMOVED and migrated to MongoDB.
All email tracking functionality now uses MongoDB through EmailTrackingMongo class.

See: database/models/email_tracking/email_tracking.py for MongoDB implementation

MIGRATION NOTES:
- 148 Django EmailTracking records successfully migrated to MongoDB
- Collection: email_tracking_enhanced 
- All analytics now use MongoDB aggregation pipelines
- Ryan Balloo's simulation data successfully migrated and accessible
"""

from django.db import models

# No Django models for email tracking - all data is in MongoDB
# Use EmailTrackingMongo class instead:
# from database.models.email_tracking.email_tracking import EmailTrackingMongo

class DatabaseMigrationLog(models.Model):
    """
    Log of database migrations performed
    """
    migration_name = models.CharField(max_length=200)
    source_system = models.CharField(max_length=50)  # 'django', 'mongodb', etc.
    target_system = models.CharField(max_length=50)
    records_migrated = models.IntegerField(default=0)
    migration_date = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'migration_log'
        ordering = ['-migration_date']
    
    def __str__(self):
        return f"{self.migration_name} ({self.records_migrated} records)"
