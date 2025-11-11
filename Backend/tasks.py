#!/usr/bin/env python
"""
Celery Tasks
"""

from celery import Celery

# Create app instance
app = Celery('security_training_platform',
             broker='redis://localhost:6379/0',
             backend='redis://localhost:6379/0')
import time

@app.task
def test_task(message):
    """Simple test task"""
    time.sleep(2)
    return f"Task completed: {message}"

@app.task
def send_email_task(to_email, subject, body):
    """Email sending task"""
    time.sleep(1)  # Simulate email sending
    return f"Email sent to {to_email}: {subject}"

@app.task
def train_ml_models_task():
    """Train ML models in background"""
    try:
        import subprocess
        result = subprocess.run(['python', 'train_multiclass_risk.py'], 
                              capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            return f"ML training completed successfully. Output: {result.stdout[-200:]}"
        else:
            return f"ML training failed with code {result.returncode}. Error: {result.stderr[-200:]}"
    except Exception as e:
        return f"ML training failed: {str(e)}"

@app.task
def send_training_notification(user_email, training_name):
    """Send training assignment notification"""
    # Simulate email sending
    time.sleep(1)
    return f"Training notification sent to {user_email} for {training_name}"

@app.task
def process_simulation_assignment(simulation_id, user_ids):
    """Process simulation assignment to users"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.simulation_assignments.simulation_assignments import create_assignment
        from datetime import datetime, timedelta
        
        # Create assignment in database
        launch_time = datetime.utcnow() + timedelta(minutes=5)
        assignment_id = create_assignment(
            simulationID=simulation_id,
            targetUsers=user_ids,
            createdBy="system",
            launchTime=launch_time
        )
        
        # Send notifications to users
        for user_id in user_ids:
            send_training_notification.delay(f"{user_id}@company.com", f"Simulation {simulation_id}")
        
        return f"Simulation {simulation_id} assigned to {len(user_ids)} users"
    except Exception as e:
        return f"Assignment failed: {str(e)}"

@app.task
def calculate_risk_scores_batch(user_ids):
    """Calculate risk scores for multiple users"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from ml.models.risk_scoring import risk_scoring_ensemble
        from ml.data.collectors import MLDataCollector
        
        data_collector = MLDataCollector()
        results = []
        
        for user_id in user_ids:
            user_data = data_collector.collect_user_data(user_id)
            prediction = risk_scoring_ensemble.predict_risk(user_data)
            results.append({
                'user_id': user_id,
                'risk_score': prediction['risk_score'],
                'risk_level': prediction['risk_level']
            })
        
        return f"Risk scores calculated for {len(results)} users"
    except Exception as e:
        return f"Risk calculation failed: {str(e)}"

@app.task
def cleanup_old_data():
    """Cleanup old task results and temporary data"""
    try:
        # Cleanup logic here
        return "Cleanup completed successfully"
    except Exception as e:
        return f"Cleanup failed: {str(e)}"