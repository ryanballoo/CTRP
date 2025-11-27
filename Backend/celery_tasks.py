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
def recalculate_user_risk_score(user_id, employee_id, interaction_type, email_address=None):
    """
    Recalculate user risk score based on phishing email interaction
    
    Args:
        user_id: User ID from tracking
        employee_id: Employee ID from tracking
        interaction_type: 'clicked' or 'opened'
        email_address: Email address for lookup
    """
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.users.users import get_user_by_id, get_user_by_email, update_user_risk_score
        from database.mongoConnection.mongoConnection import db
        
        # Get user data
        user = None
        if employee_id:
            user = get_user_by_id(employee_id)
        if not user and email_address:
            user = get_user_by_email(email_address)
        if not user and user_id:
            user = get_user_by_id(user_id)
        
        if not user:
            return f"User not found: {employee_id or user_id}"
        
        actual_user_id = user.get('userID') or user.get('_id')
        current_risk = user.get('riskScore', 5.0)
        
        # Get all interactions for this user
        user_emails = [email_address] if email_address else []
        if user.get('email'):
            user_emails.append(user.get('email'))
        
        interactions = list(db['email_tracking_enhanced'].find({
            'email_address': {'$in': user_emails}
        }))
        
        # Calculate risk based on interactions
        total_emails = len(interactions)
        clicked_count = sum(1 for i in interactions if i.get('is_clicked', False))
        opened_count = sum(1 for i in interactions if i.get('is_opened', False))
        
        if total_emails == 0:
            new_risk_score = 30  # Default low risk (no phishing interaction history)
        else:
            # Calculate click rate and open rate
            click_rate = clicked_count / total_emails
            open_rate = opened_count / total_emails
            
            # Risk calculation: clicks are 70% weight, opens are 30%
            # Scale to 0-100 range
            calculated_risk = (click_rate * 0.7 + open_rate * 0.3) * 100
            
            # Adjust based on current interaction
            if interaction_type == 'clicked':
                # Clicking is high risk - boost score significantly
                new_risk_score = max(calculated_risk, 70.0)
                # Add penalty for each click
                new_risk_score = min(new_risk_score + (clicked_count * 2), 100.0)
            elif interaction_type == 'opened':
                # Opening is medium risk
                new_risk_score = max(calculated_risk, 40.0)
                # Add small penalty for opens
                new_risk_score = min(new_risk_score + (opened_count * 1), 80.0)
            else:
                new_risk_score = calculated_risk
            
            # Round to nearest integer
            new_risk_score = round(new_risk_score)
        
        # Update user risk score in database
        update_result = update_user_risk_score(actual_user_id, new_risk_score)
        
        return {
            'user_id': actual_user_id,
            'email': email_address,
            'interaction_type': interaction_type,
            'previous_risk': current_risk,
            'new_risk_score': new_risk_score,
            'total_emails': total_emails,
            'clicked_count': clicked_count,
            'opened_count': opened_count,
            'update_result': update_result
        }
        
    except Exception as e:
        import traceback
        return f"Risk calculation failed for {user_id}: {str(e)}\n{traceback.format_exc()}"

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
            {"risk_level": "HIGH", "organizationID": "ORG-542ABC3460"},
            {"userID": 1, "email": 1, "firstName": 1, "lastName": 1, "department": 1, "organizationID": 1}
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
                {"role": "SECURITYADMIN", "organizationID": "ORG-542ABC3460"},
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
                    "organizationID": "ORG-542ABC3460",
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
        current_time = datetime.utcnow()
        
        # Format interaction type for display
        interaction_display = "Clicked Link" if interaction_type == "clicked" else "Opened Email"
        action_verb = "clicked a link in" if interaction_type == "clicked" else "opened"
        
        for admin_user in admin_users:
            # Create notification
            notification = {
                "notificationID": f"INTERACTION-{current_time.strftime('%Y%m%d%H%M%S')}-{employee_email}-{admin_user['userID']}",
                "userID": admin_user['userID'],
                "organizationID": organization_id,
                "type": "employee_interaction",
                "title": f"Employee {interaction_display} Alert",
                "message": f"Employee {employee_email} {action_verb} a phishing simulation email.",
                "created_at": current_time.isoformat(),
                "read": False,
                "priority": "high",
                "metadata": {
                    "employee_email": employee_email,
                    "simulationID": tracking_record.get('simulation_id'),
                    "interaction_type": interaction_type,
                    "tracking_id": str(tracking_id),
                    "subject": tracking_record.get('subject', 'N/A'),
                    "timestamp": current_time.isoformat()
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
                "organizationID": "ORG-542ABC3460"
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
                {"role": "SECURITYADMIN", "organizationID": "ORG-542ABC3460"},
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
                    "organizationID": "ORG-542ABC3460",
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

@app.task
def sync_training_metrics_task():
    """Sync training metrics from training_metrics collection to users collection"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.training_metrics.training_metrics import sync_metrics_to_user_collection
        
        sync_metrics_to_user_collection()
        
        return "Training metrics synced to users collection successfully"
    except Exception as e:
        return f"Training metrics sync failed: {str(e)}"

@app.task
def sync_user_analytics_task():
    """Sync user analytics from user_analytics collection to users collection"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.mongoConnection import db
        from datetime import datetime
        
        # Get all user analytics
        all_analytics = db["user_analytics"].find({})
        
        updated_count = 0
        for analytics in all_analytics:
            userID = analytics["userID"]
            
            # Sync matching features from user_analytics to users
            update_data = {
                "avg_response_time": analytics.get("avg_response_time", 0),
                "click_through_rate": analytics.get("click_through_rate", 0),
                "failed_simulations": analytics.get("failed_simulations", 0),
                "feedback_participation_rate": analytics.get("feedback_participation_rate", 0),
                "login_consistency": analytics.get("login_consistency", 0),
                "total_sessions": analytics.get("total_sessions", 0),
                "total_simulations": analytics.get("total_simulations", 0),
                "avg_sessions_per_week": analytics.get("avg_sessions_per_week", 0),
                "avg_session_duration": analytics.get("avg_session_duration", 0)
            }
            
            db["users"].update_one(
                {"userID": userID},
                {"$set": update_data}
            )
            updated_count += 1
        
        return f"User analytics synced for {updated_count} users successfully"
    except Exception as e:
        return f"User analytics sync failed: {str(e)}"



@app.task
def send_notification_task(user_id, title, message, notification_type="INFO", priority="MEDIUM"):
    """Send notification to specific user"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.mongoConnection import db
        from datetime import datetime
        
        notification = {
            "notificationID": f"NOTIF-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user_id}",
            "userID": user_id,
            "type": notification_type,
            "title": title,
            "message": message,
            "timestamp": datetime.utcnow(),
            "read": False,
            "priority": priority
        }
        
        db["notifications"].insert_one(notification)
        return f"Notification sent to {user_id}: {title}"
    except Exception as e:
        return f"Notification failed: {str(e)}"

@app.task
def broadcast_notification_task(organization_id, title, message, notification_type="INFO", priority="MEDIUM"):
    """Broadcast notification to all users in organization"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.mongoConnection import db
        from datetime import datetime
        
        # Get all users in organization
        users = list(db["users"].find(
            {"organizationID": organization_id},
            {"userID": 1}
        ))
        
        notifications_sent = 0
        for user in users:
            notification = {
                "notificationID": f"BROADCAST-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user['userID']}",
                "userID": user['userID'],
                "organizationID": organization_id,
                "type": notification_type,
                "title": title,
                "message": message,
                "timestamp": datetime.utcnow(),
                "read": False,
                "priority": priority
            }
            
            db["notifications"].insert_one(notification)
            notifications_sent += 1
        
        return f"Broadcast notification sent to {notifications_sent} users in organization {organization_id}"
    except Exception as e:
        return f"Broadcast notification failed: {str(e)}"

@app.task
def cleanup_old_notifications_task():
    """Clean up old notifications (older than 30 days)"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.mongoConnection import db
        from datetime import datetime, timedelta
        
        # Delete notifications older than 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        result = db["notifications"].delete_many({
            "timestamp": {"$lt": thirty_days_ago}
        })
        
        return f"Cleaned up {result.deleted_count} old notifications"
    except Exception as e:
        return f"Notification cleanup failed: {str(e)}"

@app.task
def sync_email_tracking_task():
    """Sync failed simulations from email_tracking_enhanced to users collection"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.mongoConnection import db
        
        # Get all email tracking records where is_opened = true (failed simulations)
        failed_simulations = db["email_tracking_enhanced"].aggregate([
            {"$match": {"is_opened": True}},
            {"$group": {
                "_id": "$user_id",
                "failed_count": {"$sum": 1},
                "total_simulations": {"$sum": 1}
            }}
        ])
        
        updated_count = 0
        for sim_data in failed_simulations:
            user_id = sim_data["_id"]
            if not user_id:
                continue
                
            # Update user's failed_simulations count
            db["users"].update_one(
                {"userID": user_id},
                {"$set": {
                    "failed_simulations": sim_data["failed_count"],
                    "total_simulations": sim_data["total_simulations"]
                }}
            )
            updated_count += 1
        
        return f"Email tracking sync completed: {updated_count} users updated with failed simulation counts"
    except Exception as e:
        return f"Email tracking sync failed: {str(e)}"

@app.task
def send_training_assignment_notification(user_id, module_id, module_title, assigned_by):
    """Send notification when training module is assigned to user"""
    try:
        import sys
        import os
        sys.path.append(os.getcwd())
        
        from database.models.mongoConnection import db
        from datetime import datetime
        
        # Get user details
        user = db["users"].find_one(
            {"userID": user_id},
            {"firstName": 1, "lastName": 1, "organizationID": 1}
        )
        
        if not user:
            return f"User {user_id} not found"
        
        user_name = f"{user.get('firstName', '')} {user.get('lastName', '')}".strip()
        if not user_name:
            user_name = user_id
        
        # Create notification for the user
        notification = {
            "notificationID": f"TRAINING-ASSIGN-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user_id}",
            "userID": user_id,
            "organizationID": user.get('organizationID'),
            "type": "TRAINING_ASSIGNMENT",
            "title": "New Training Module Assigned",
            "message": f"You have been assigned the training module: {module_title}",
            "timestamp": datetime.utcnow(),
            "read": False,
            "priority": "MEDIUM",
            "metadata": {
                "moduleId": module_id,
                "moduleTitle": module_title,
                "assignedBy": assigned_by,
                "assignedAt": datetime.utcnow().isoformat()
            }
        }
        
        db["notifications"].insert_one(notification)
        
        # Also notify admins about the assignment
        admin_users = list(db["users"].find(
            {"role": "SECURITYADMIN", "organizationID": user.get('organizationID')},
            {"userID": 1}
        ))
        
        for admin_user in admin_users:
            admin_notification = {
                "notificationID": f"TRAINING-ASSIGN-ADMIN-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{admin_user['userID']}",
                "userID": admin_user['userID'],
                "organizationID": user.get('organizationID'),
                "type": "TRAINING_ASSIGNMENT",
                "title": "Training Module Assigned",
                "message": f"Training module '{module_title}' has been assigned to {user_name}",
                "timestamp": datetime.utcnow(),
                "read": False,
                "priority": "LOW",
                "metadata": {
                    "targetUser": user_id,
                    "targetUserName": user_name,
                    "moduleId": module_id,
                    "moduleTitle": module_title,
                    "assignedBy": assigned_by
                }
            }
            db["notifications"].insert_one(admin_notification)
        
        return f"Training assignment notifications sent for {module_title} to {user_name} and {len(admin_users)} admins"
    except Exception as e:
        return f"Training assignment notification failed: {str(e)}"