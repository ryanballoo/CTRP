#!/usr/bin/env python
"""
Celery Application Configuration
"""

from celery import Celery
from celery.schedules import crontab
import os

# Configure Celery
app = Celery('security_training_platform')

# Configuration
app.conf.update(
    broker_url='redis://localhost:6379/0',
    result_backend='redis://localhost:6379/0',
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    beat_schedule={
        'train-ml-models-every-hour': {
            'task': 'tasks.train_ml_models_task',
            'schedule': 3600.0,  # Every 1 hour (3600 seconds)
        },
        'check-high-risk-users': {
            'task': 'tasks.check_high_risk_alerts_task',
            'schedule': 60.0,  # Every 1 minute
        },
        'check-failed-simulations': {
            'task': 'tasks.check_failed_simulation_alerts_task',
            'schedule': 45.0,  # Every 45 seconds
        },
    },
)

# Tasks will be registered when imported

if __name__ == '__main__':
    app.start()