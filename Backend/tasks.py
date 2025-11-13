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

@app.task
def check_high_risk_alerts_task():
    """Check for users with HIGH risk scores and send alerts"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.mongoConnection import db
        from datetime import datetime
        
        # Find users with HIGH risk scores
        high_risk_users = list(db["users"].find(
            {"risk_level": "HIGH", "organizationID": "ORG-AB0DF98EDA"},
            {"userID": 1, "email": 1, "name": 1}
        ))
        
        alerts_sent = 0
        for user in high_risk_users:
            # Check if recent alert exists for this user (avoid spam - only check last hour)
            from datetime import timedelta
            one_hour_ago = datetime.utcnow() - timedelta(hours=1)
            # Check if any admin already has this alert (avoid spam)
            existing = db["notifications"].find_one({
                "type": "ALERT",
                "message": {"$regex": f"User {user.get('name', user['userID'])} has a HIGH risk score"},
                "timestamp": {"$gte": one_hour_ago}
            })
            
            if not existing:
                # Find all SECURITYADMIN users in the organization to notify
                admin_users = list(db["users"].find(
                    {"role": "SECURITYADMIN", "organizationID": "ORG-AB0DF98EDA"},
                    {"userID": 1}
                ))
                
                # Create notification for each admin
                for admin_user in admin_users:
                    notification = {
                        "notificationID": f"ALERT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user['userID']}-{admin_user['userID']}",
                        "userID": admin_user['userID'],
                        "organizationID": "ORG-AB0DF98EDA",
                    "type": "ALERT",
                    "title": "High Risk User Alert",
                    "message": f"User {user.get('name', user['userID'])} has a HIGH risk score",
                    "timestamp": datetime.utcnow(),
                    "read": False,
                    "priority": "HIGH"
                    }
                    db["notifications"].insert_one(notification)
                    alerts_sent += 1
            
        return f"Checked high risk users: {alerts_sent} web notifications created"
    except Exception as e:
        return f"High risk check failed: {str(e)}"

@app.task
def check_failed_simulation_alerts_task():
    """Check for recent failed simulations and send alerts"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.mongoConnection import db
        from datetime import datetime, timedelta
        
        # Check for failed simulations in last 5 minutes
        five_minutes_ago = datetime.utcnow() - timedelta(minutes=5)
        
        failed_sims = list(db["simulation_results"].find(
            {
                "result": "FAILED",
                "timestamp": {"$gte": five_minutes_ago},
                "organizationID": "ORG-AB0DF98EDA"
            },
            {"userID": 1, "simulationID": 1, "timestamp": 1}
        ))
        
        alerts_sent = 0
        for sim in failed_sims:
            # Get user details
            user = db["users"].find_one(
                {"userID": sim["userID"]},
                {"name": 1, "email": 1}
            )
            
            user_name = user.get("name", sim["userID"]) if user else sim["userID"]
            
            # Find all SECURITYADMIN users in the organization to notify
            admin_users = list(db["users"].find(
                {"role": "SECURITYADMIN", "organizationID": "ORG-AB0DF98EDA"},
                {"userID": 1}
            ))
            
            # Create notification for each admin
            for admin_user in admin_users:
                notification = {
                    "notificationID": f"SIM-FAIL-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{sim['userID']}-{admin_user['userID']}",
                    "userID": admin_user['userID'],
                    "organizationID": "ORG-AB0DF98EDA",
                "type": "WARNING",
                "title": "Simulation Failure Alert",
                "message": f"{user_name} failed simulation {sim['simulationID']}",
                "timestamp": datetime.utcnow(),
                "read": False,
                "priority": "MEDIUM"
                }
                db["notifications"].insert_one(notification)
                alerts_sent += 1
            
        return f"Checked failed simulations: {alerts_sent} web notifications created"
    except Exception as e:
        return f"Failed simulation check failed: {str(e)}"