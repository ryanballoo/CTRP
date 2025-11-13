#!/usr/bin/env python
"""
Test new Celery setup
"""

from tasks import test_task, send_email_task, process_simulation_task

def test_celery():
    print("Testing Celery tasks...")
    print("-" * 30)
    
    # Test 1: Simple task
    result1 = test_task.delay("Hello World!")
    print(f"✅ Test task queued: {result1.id}")
    
    # Test 2: Email task
    result2 = send_email_task.delay("user@example.com", "Test Subject", "Test Body")
    print(f"✅ Email task queued: {result2.id}")
    
    # Test 3: Simulation task
    result3 = process_simulation_task.delay("SIM-001", ["user1", "user2", "user3"])
    print(f"✅ Simulation task queued: {result3.id}")
    
    print("-" * 30)
    print("Tasks queued successfully!")
    print("Start worker with: start_celery.bat")
    print("Or manually: celery -A celery_app worker --loglevel=info --pool=solo")

if __name__ == "__main__":
    test_celery()