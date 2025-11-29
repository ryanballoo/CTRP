@echo off
echo Starting Notification System...
echo.

echo Starting Celery Worker...
start "Celery Worker" cmd /k "celery -A celery_tasks worker --loglevel=info --pool=solo"

timeout /t 3 /nobreak > nul

echo Starting Celery Beat Scheduler...
start "Celery Beat" cmd /k "celery -A celery_tasks beat --loglevel=info"

echo.
echo ✅ Notification system started!
echo.
echo Windows opened:
echo - Celery Worker (processes tasks)
echo - Celery Beat (schedules periodic tasks)
echo.
echo The system will now:
echo - Check for high-risk users every 1 minute
echo - Check for failed simulations every 30 seconds
echo - Send training assignment notifications when modules are assigned
echo.
pause