#!/usr/bin/env python
"""
Celery Application Configuration
"""

from celery import Celery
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
)

# Tasks will be registered when imported

if __name__ == '__main__':
    app.start()