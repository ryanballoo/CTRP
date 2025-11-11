#!/usr/bin/env python
"""
Test training tasks integration
"""

from tasks import (
    train_ml_models_task,
    process_simulation_assignment, 
    calculate_risk_scores_batch,
    send_training_notification
)

def test_training_integration():
    print("Testing Training Tasks Integration...")
    print("-" * 40)
    
    # Test 1: ML Training
    print("1. Starting ML model training...")
    task1 = train_ml_models_task.delay()
    print(f"   Task ID: {task1.id}")
    
    # Test 2: Simulation Assignment
    print("2. Assigning simulation to users...")
    task2 = process_simulation_assignment.delay("SIM-PHISHING-001", ["USR-001", "USR-002"])
    print(f"   Task ID: {task2.id}")
    
    # Test 3: Batch Risk Calculation
    print("3. Calculating risk scores...")
    task3 = calculate_risk_scores_batch.delay(["USR-001", "USR-002", "USR-003"])
    print(f"   Task ID: {task3.id}")
    
    # Test 4: Training Notification
    print("4. Sending training notification...")
    task4 = send_training_notification.delay("user@company.com", "Security Awareness Training")
    print(f"   Task ID: {task4.id}")
    
    print("-" * 40)
    print("✅ All training tasks queued successfully!")
    print("Check Celery worker logs to see task execution")

if __name__ == "__main__":
    test_training_integration()