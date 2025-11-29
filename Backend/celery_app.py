#!/usr/bin/env python
"""
Celery Application Configuration
"""

import os
import sys

# Add current directory to Python path to ensure imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the existing Celery app from celery_tasks.py
from celery_tasks import app

# Configure additional Celery settings
app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_max_tasks_per_child=1000,
    beat_schedule={
        'train-ml-models-every-hour': {
            'task': 'celery_tasks.train_ml_models_task',
            'schedule': 3600.0,  # Every 1 hour (3600 seconds)
        },
        'check-high-risk-users': {
            'task': 'celery_tasks.check_high_risk_alerts_task',
            'schedule': 60.0,  # Every 1 minute
        },
        'check-failed-simulations': {
            'task': 'celery_tasks.check_failed_simulation_alerts_task',
            'schedule': 30.0,  # Every 30 seconds
        },
        'process-email-interaction-alerts': {
            'task': 'celery_tasks.process_employee_interaction_alert',
            'schedule': 30.0,  # Every 30 seconds
        },
        'cleanup-old-notifications': {
            'task': 'celery_tasks.cleanup_old_notifications_task',
            'schedule': 86400.0,  # Every 24 hours
        },
        'sync-email-tracking': {
            'task': 'celery_tasks.sync_email_tracking_task',
            'schedule': 30.0,  # Every 30 seconds
        },
        'sync-training-metrics': {
            'task': 'celery_tasks.sync_training_metrics_task',
            'schedule': 30.0,  # Every 30 seconds
        },
        'sync-user-analytics': {
            'task': 'celery_tasks.sync_user_analytics_task',
            'schedule': 30.0,  # Every 30 seconds
        },



    },
)

# Auto-discover tasks from Django apps if Django is configured
if 'DJANGO_SETTINGS_MODULE' in os.environ:
    try:
        import django
        from django.conf import settings
        django.setup()
        app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)
    except Exception as e:
        print(f"Django autodiscovery failed: {e}")

# Export for celery command line
celery = app

if __name__ == '__main__':
    app.start()