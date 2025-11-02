#!/usr/bin/env python
"""
Celery Worker Startup Script
============================

Start Celery worker for background task processing
"""

import os
import sys
import subprocess

def start_celery_worker():
    """Start Celery worker"""
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
    
    # Celery worker command
    cmd = [
        sys.executable, '-m', 'celery', 
        '-A', 'Backend.celery_app',
        'worker',
        '--loglevel=info',
        '--concurrency=4'
    ]
    
    print("Starting Celery worker...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\nCelery worker stopped")
    except subprocess.CalledProcessError as e:
        print(f"Celery worker failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(start_celery_worker())