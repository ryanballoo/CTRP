@echo off
echo Starting Celery Beat Scheduler...
celery -A celery_app beat --loglevel=info
pause