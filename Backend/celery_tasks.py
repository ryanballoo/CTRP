#!/usr/bin/env python
"""
Celery Tasks
"""

from celery import Celery

# Create app instance
app = Celery('security_training_platform',
             broker='redis://localhost:6379/0',
             backend='redis://localhost:6379/0')

# Export for celery command line
celery = app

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
            {"userID": 1, "email": 1, "firstName": 1, "lastName": 1, "department": 1}
        ))
        
        # Check if we've already sent alerts for high risk users in the last 24 hours
        from datetime import timedelta
        one_day_ago = datetime.utcnow() - timedelta(hours=24)
        
        alerts_sent = 0
        for user in high_risk_users:
                
            # Get user's full name
            user_name = f"{user.get('firstName', '')} {user.get('lastName', '')}".strip()
            if not user_name:
                user_name = user.get('email', user['userID']).split('@')[0]
            
            user_dept = user.get('department', 'Unknown Department')
            
            # Find all SECURITYADMIN users in the organization to notify
            admin_users = list(db["users"].find(
                {"role": "SECURITYADMIN", "organizationID": "ORG-AB0DF98EDA"},
                {"userID": 1}
            ))
            
            # Create notification for each admin (check duplicates per admin)
            for admin_user in admin_users:
                # Check if this specific admin already got alert for this user in last 24 hours
                existing_alert = db["notifications"].find_one({
                    "userID": admin_user['userID'],
                    "type": "ALERT",
                    "title": "High Risk User Alert",
                    "metadata.userID": user['userID'],
                    "timestamp": {"$gte": one_day_ago}
                })
                
                if existing_alert:
                    continue  # Skip if already notified this admin about this user
                
                notification = {
                    "notificationID": f"ALERT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user['userID']}-{admin_user['userID']}",
                    "userID": admin_user['userID'],
                    "organizationID": "ORG-AB0DF98EDA",
                    "type": "ALERT",
                    "title": "High Risk User Alert",
                    "message": f"{user_name} ({user_dept}) has a HIGH risk score",
                    "timestamp": datetime.utcnow(),
                    "read": False,
                    "priority": "HIGH",
                    "metadata": {
                        "userName": user_name,
                        "userID": user['userID'],
                        "department": user_dept,
                        "email": user.get('email')
                    }
                }
                db["notifications"].insert_one(notification)
                alerts_sent += 1
            
        return f"Checked high risk users: {alerts_sent} web notifications created"
    except Exception as e:
        return f"High risk check failed: {str(e)}"

@app.task
def process_employee_interaction_alert(tracking_id, interaction_type):
    """Process employee email interaction and create alerts for admins"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from datetime import datetime
        from pymongo import MongoClient
        
        # Direct MongoDB connection (no Django needed)
        client = MongoClient('mongodb+srv://cybernest82_db_user:Y9TXS9fyQgpLMQJR@ctrp.bcfvwan.mongodb.net/')
        db = client['ctrp_db']
        
        # Get tracking record directly from MongoDB
        # Tracking ID is a UUID string, not ObjectId
        tracking_record = db["email_tracking_enhanced"].find_one({"_id": tracking_id})
        
        if not tracking_record:
            return f"Tracking record not found: {tracking_id}"
        
        # Only process if we have employee data
        employee_email = tracking_record.get('email_address')
        organization_id = tracking_record.get('organization_id')
        
        if not employee_email or not organization_id:
            return "No employee data available for alert processing"
        
        # Get organization admins
        admin_users = list(db["users"].find(
            {"role": "SECURITYADMIN", "organizationID": organization_id},
            {"userID": 1}
        ))
        
        if not admin_users:
            return "No admin users found for notifications"
        
        alerts_sent = 0
        for admin_user in admin_users:
            # Create notification
            notification = {
                "notificationID": f"INTERACTION-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{employee_email}-{admin_user['userID']}",
                "userID": admin_user['userID'],
                "organizationID": organization_id,
                "type": "employee_interaction",
                "title": f"Employee {interaction_type.replace('_', ' ').title()} Alert",
                "message": f"Employee {employee_email} has {interaction_type.replace('_', ' ')} a phishing simulation email.",
                "created_at": datetime.utcnow(),
                "read": False,
                "priority": "high",
                "metadata": {
                    "employee_email": employee_email,
                    "simulationID": tracking_record.get('simulation_id'),
                    "interaction_type": interaction_type,
                    "tracking_id": str(tracking_id),
                    "subject": tracking_record.get('subject', 'N/A'),
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
            db["notifications"].insert_one(notification)
            alerts_sent += 1
        
        return f"Interaction alert processed: {alerts_sent} notifications sent for {interaction_type}"
        
    except Exception as e:
        return f"Failed to process interaction alert: {str(e)}"

@app.task
def check_failed_simulation_alerts_task():
    """Check for users who failed simulations and send alerts"""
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
                {"firstName": 1, "lastName": 1, "email": 1, "department": 1}
            )
            
            if user:
                user_name = f"{user.get('firstName', '')} {user.get('lastName', '')}".strip()
                if not user_name:
                    user_name = user.get('email', sim['userID']).split('@')[0]
                user_dept = user.get('department', 'Unknown Department')
            else:
                user_name = sim['userID']
                user_dept = 'Unknown Department'
            
            # Find all SECURITYADMIN users in the organization to notify
            admin_users = list(db["users"].find(
                {"role": "SECURITYADMIN", "organizationID": "ORG-AB0DF98EDA"},
                {"userID": 1}
            ))
            
            # Create notification for each admin (check duplicates per admin)
            for admin_user in admin_users:
                # Check if this admin already got alert for this specific simulation failure
                existing_alert = db["notifications"].find_one({
                    "userID": admin_user['userID'],
                    "type": "WARNING",
                    "title": "Simulation Failure Alert",
                    "metadata.userID": sim['userID'],
                    "metadata.simulationID": sim['simulationID']
                })
                
                if existing_alert:
                    continue  # Skip if already notified this admin about this failure
                
                notification = {
                    "notificationID": f"SIM-FAIL-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{sim['userID']}-{admin_user['userID']}",
                    "userID": admin_user['userID'],
                    "organizationID": "ORG-AB0DF98EDA",
                    "type": "WARNING",
                    "title": "Simulation Failure Alert",
                    "message": f"{user_name} ({user_dept}) failed simulation {sim['simulationID']}",
                    "timestamp": datetime.utcnow(),
                    "read": False,
                    "priority": "MEDIUM",
                    "metadata": {
                        "userName": user_name,
                        "userID": sim['userID'],
                        "department": user_dept,
                        "simulationID": sim['simulationID'],
                        "email": user.get('email') if user else None
                    }
                }
                db["notifications"].insert_one(notification)
                alerts_sent += 1
            
        return f"Checked failed simulations: {alerts_sent} web notifications created"
    except Exception as e:
        return f"Failed simulation check failed: {str(e)}"