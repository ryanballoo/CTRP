# Production Setup Guide

## Prerequisites
1. **Install Redis Server (Windows)**
   
   **Option A: Download & Install**
   - Download: https://github.com/tporadowski/redis/releases
   - Get `Redis-x64-5.0.14.1.msi`
   - Run installer → Next → Next → Install
   
   **Option B: Portable Version**
   - Download: https://github.com/microsoftarchive/redis/releases
   - Extract `redis-server.exe` to a folder
   - Run `redis-server.exe` directly

2. **Install Python Dependencies**
   ```bash
   pip install celery redis
   ```

## Production Deployment

### 1. Start Redis Server
```bash
redis-server
```

### 2. Start Celery Worker (Background Tasks)
```bash
# In project directory
celery -A Backend worker --loglevel=info --concurrency=4
```

### 3. Start Django Server
```bash
python manage.py runserver
```

### 4. Optional: Celery Monitoring
```bash
# Start Flower (Celery monitoring tool)
pip install flower
celery -A Backend flower
# Access at: http://localhost:5555
```

## Production Architecture

```
[Django API] → [Redis Queue] → [Celery Workers] → [Simulation Tasks]
     ↓              ↓              ↓                    ↓
[HTTP Response] [Task Queue]  [Background]        [Email/SMS]
```

## Benefits
- ✅ Non-blocking API responses
- ✅ Scalable background processing  
- ✅ Task retry on failure
- ✅ Distributed workers across servers
- ✅ Real-time monitoring with Flower

## Environment Variables (.env)
```
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```