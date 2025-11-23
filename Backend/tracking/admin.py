# tracking/admin.py
"""
Email Tracking Admin - MONGODB MIGRATION COMPLETE

Django EmailTracking admin has been removed.
All email tracking is now handled via MongoDB.

For admin access to email tracking data:
1. Use MongoDB Compass or similar tools to view email_tracking_enhanced collection
2. Use the new analytics endpoints at /track/mongodb/analytics/
3. Access analytics through the frontend Simulation Analytics Modal

MIGRATION NOTES:
- EmailTracking Django admin removed
- All data migrated to MongoDB email_tracking_enhanced collection
- Use MongoDB analytics endpoints for data access
"""

from django.contrib import admin
from .models import DatabaseMigrationLog

@admin.register(DatabaseMigrationLog)  
class DatabaseMigrationLogAdmin(admin.ModelAdmin):
    list_display = ('migration_name', 'source_system', 'target_system', 'records_migrated', 'success', 'migration_date')
    list_filter = ('success', 'source_system', 'target_system', 'migration_date')
    search_fields = ('migration_name', 'notes')
    readonly_fields = ('migration_date',)
    ordering = ('-migration_date',)
    
    fieldsets = (
        ('Migration Details', {
            'fields': ('migration_name', 'source_system', 'target_system', 'records_migrated')
        }),
        ('Status', {
            'fields': ('success', 'migration_date', 'notes')
        })
    )
    
    def has_add_permission(self, request):
        return True
        
    def has_change_permission(self, request, obj=None):
        return False  # Migration logs are read-only after creation
        
    def has_delete_permission(self, request, obj=None):
        return False  # Don't allow deletion of migration logs
