from database.models.mongoConnection import db
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

collectionName = "user_activity_tracking"

def _is_security_admin(user_id):
    """Check if user is a security admin (should not be tracked)"""
    try:
        user = db["users"].find_one({"userID": user_id})
        return user and user.get('role') == 'SECURITYADMIN'
    except:
        return False

def track_login(user_id, organization_id):
    """Track user login - increment total_sessions"""
    try:
        if _is_security_admin(user_id):
            return True
            
        now = datetime.utcnow()
        
        # Increment total sessions and update last login
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$inc": {"total_sessions": 1},
                "$set": {
                    "organizationID": organization_id,
                    "last_login": now,
                    "last_updated": now
                },
                "$push": {
                    "login_history": {
                        "timestamp": now,
                        "date": now.strftime("%Y-%m-%d")
                    }
                }
            },
            upsert=True
        )
        
        # Calculate weekly metrics
        calculate_weekly_metrics(user_id)
        return True
        
    except Exception as e:
        logger.error(f"Error tracking login for user {user_id}: {e}")
        return False

def track_page_visit(user_id, page_path):
    """Track page visits - increment click_through_rate"""
    try:
        if _is_security_admin(user_id):
            return True
            
        now = datetime.utcnow()
        
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$inc": {"click_through_rate": 1},
                "$set": {"last_updated": now},
                "$push": {
                    "page_visits": {
                        "page": page_path,
                        "timestamp": now
                    }
                }
            },
            upsert=True
        )
        return True
        
    except Exception as e:
        logger.error(f"Error tracking page visit for user {user_id}: {e}")
        return False

def track_session_duration(user_id, session_duration_minutes):
    """Track session duration"""
    try:
        if _is_security_admin(user_id):
            return True
            
        now = datetime.utcnow()
        
        # Get current data to calculate running average
        current = db[collectionName].find_one({"userID": user_id})
        
        if current:
            total_duration = current.get("total_session_duration", 0) + session_duration_minutes
            session_count = current.get("total_sessions", 1)
            avg_duration = total_duration / session_count if session_count > 0 else session_duration_minutes
        else:
            total_duration = session_duration_minutes
            avg_duration = session_duration_minutes
        
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$set": {
                    "total_session_duration": total_duration,
                    "avg_session_duration": avg_duration,
                    "last_updated": now
                }
            },
            upsert=True
        )
        return True
        
    except Exception as e:
        logger.error(f"Error tracking session duration for user {user_id}: {e}")
        return False

def calculate_weekly_metrics(user_id):
    """Calculate avg_sessions_per_week and login_consistency"""
    try:
        if _is_security_admin(user_id):
            return True
            
        activity = db[collectionName].find_one({"userID": user_id})
        if not activity:
            return False
        
        # Get user account creation date
        user = db["users"].find_one({"userID": user_id})
        if not user:
            return False
        
        account_creation = user.get("accountCreation", datetime.utcnow())
        weeks_since_creation = max(1, (datetime.utcnow() - account_creation).days / 7)
        
        # Calculate avg sessions per week
        total_sessions = activity.get("total_sessions", 0)
        avg_sessions_per_week = total_sessions / weeks_since_creation
        
        # Calculate login consistency (days logged in last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        login_history = activity.get("login_history", [])
        
        # Count unique days logged in last 7 days
        recent_login_dates = set()
        for login in login_history:
            if login.get("timestamp") and login["timestamp"] > week_ago:
                recent_login_dates.add(login.get("date"))
        
        login_consistency = len(recent_login_dates) / 7  # 0-1 scale
        
        # Update metrics
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$set": {
                    "avg_sessions_per_week": avg_sessions_per_week,
                    "login_consistency": login_consistency,
                    "last_updated": datetime.utcnow()
                }
            }
        )
        return True
        
    except Exception as e:
        logger.error(f"Error calculating weekly metrics for user {user_id}: {e}")
        return False

def calculate_quiz_response_time(user_id):
    """Calculate avg_response_time from quiz_results collection"""
    try:
        if _is_security_admin(user_id):
            return True
            
        # Get all quiz results for this user from quiz_results collection
        quiz_results = list(db["quiz_results"].find({"userID": user_id}))
        
        if not quiz_results:
            avg_response_time = 0
        else:
            total_time = 0
            response_count = 0
            
            for result in quiz_results:
                # Get completion time from quiz results
                completion_time = result.get("completionTime", 0)  # in seconds
                if completion_time > 0:
                    total_time += completion_time
                    response_count += 1
            
            avg_response_time = (total_time / response_count / 60) if response_count > 0 else 0  # Convert to minutes
        
        # Update the metric
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$set": {
                    "avg_response_time": avg_response_time,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return True
        
    except Exception as e:
        logger.error(f"Error calculating quiz response time for user {user_id}: {e}")
        return False

def get_user_activity(user_id):
    """Get activity tracking data for a user"""
    try:
        return db[collectionName].find_one({"userID": user_id})
    except Exception as e:
        logger.error(f"Error getting user activity for {user_id}: {e}")
        return None

def get_organization_activity(organization_id):
    """Get all activity data for an organization"""
    try:
        return list(db[collectionName].find({"organizationID": organization_id}))
    except Exception as e:
        logger.error(f"Error getting organization activity for {organization_id}: {e}")
        return []

def update_all_metrics(user_id):
    """Update all metrics for a user"""
    try:
        calculate_weekly_metrics(user_id)
        calculate_quiz_response_time(user_id)
        return True
    except Exception as e:
        logger.error(f"Error updating all metrics for user {user_id}: {e}")
        return False