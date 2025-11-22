from database.models.mongoConnection import db
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

collectionName = "user_analytics"

def create_or_update_analytics(user_id, organization_id, analytics_data):
    """Create or update user analytics record"""
    try:
        filter_query = {"userID": user_id}
        update_data = {
            "$set": {
                "userID": user_id,
                "organizationID": organization_id,
                "last_updated": datetime.utcnow(),
                **analytics_data
            }
        }
        
        result = db[collectionName].update_one(
            filter_query,
            update_data,
            upsert=True
        )
        
        return str(result.upserted_id) if result.upserted_id else True
    except Exception as e:
        logger.error(f"Error creating/updating analytics for user {user_id}: {e}")
        return False

def get_analytics_by_user(user_id):
    """Get analytics data for a specific user"""
    try:
        return db[collectionName].find_one({"userID": user_id})
    except Exception as e:
        logger.error(f"Error fetching analytics for user {user_id}: {e}")
        return None

def get_analytics_by_organization(organization_id):
    """Get all analytics data for an organization"""
    try:
        return list(db[collectionName].find({"organizationID": organization_id}))
    except Exception as e:
        logger.error(f"Error fetching analytics for organization {organization_id}: {e}")
        return []

def _is_security_admin(user_id):
    """Check if user is a security admin (should not be tracked)"""
    try:
        from database.models.users.users import get_user_by_userID
        user = get_user_by_userID(user_id)
        return user and user.get('role') == 'SECURITYADMIN'
    except:
        return False

def increment_session_count(user_id, organization_id):
    """Increment total sessions for a user (excludes SECURITYADMIN)"""
    try:
        # Skip tracking for security admins
        if _is_security_admin(user_id):
            return True
            
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$inc": {"total_sessions": 1},
                "$set": {
                    "organizationID": organization_id,
                    "last_login": datetime.utcnow(),
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return True
    except Exception as e:
        logger.error(f"Error incrementing session count for user {user_id}: {e}")
        return False

def update_page_visit(user_id, organization_id, page_path):
    """Track page visits for click-through rate calculation (excludes SECURITYADMIN)"""
    try:
        # Skip tracking for security admins
        if _is_security_admin(user_id):
            return True
            
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$inc": {"click_through_rate": 1},
                "$push": {
                    "page_visits": {
                        "page": page_path,
                        "timestamp": datetime.utcnow()
                    }
                },
                "$set": {
                    "organizationID": organization_id,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return True
    except Exception as e:
        logger.error(f"Error updating page visit for user {user_id}: {e}")
        return False

def update_session_duration(user_id, organization_id, session_duration_minutes):
    """Update session duration tracking automatically"""
    try:
        # Skip tracking for security admins
        if _is_security_admin(user_id):
            return True
            
        # Use atomic operations to update session duration
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$inc": {"total_session_duration": session_duration_minutes},
                "$set": {
                    "organizationID": organization_id,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        
        # Recalculate average after update
        updated_doc = db[collectionName].find_one({"userID": user_id})
        if updated_doc:
            total_duration = updated_doc.get("total_session_duration", 0)
            session_count = updated_doc.get("total_sessions", 1)
            avg_duration = total_duration / session_count if session_count > 0 else total_duration
            
            db[collectionName].update_one(
                {"userID": user_id},
                {"$set": {"avg_session_duration": avg_duration}}
            )
        
        return True
    except Exception as e:
        logger.error(f"Error updating session duration for user {user_id}: {e}")
        return False

def calculate_weekly_metrics(user_id, organization_id):
    """Calculate weekly metrics (sessions per week, consistency)"""
    try:
        # Get user's analytics data
        analytics = db[collectionName].find_one({"userID": user_id})
        if not analytics:
            return False
        
        # Calculate login consistency (days logged in last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        
        # Get login sessions from last 7 days (from users collection)
        from database.models.users.users import db as users_db, collectionName as users_collection
        user_data = users_db[users_collection].find_one({"userID": user_id})
        
        # Simple calculation - if user logged in this week, consistency = 1, else 0
        last_login = user_data.get("lastLogin") if user_data else None
        login_consistency = 1 if last_login and last_login > week_ago else 0
        
        # Calculate average sessions per week (total sessions / weeks since account creation)
        account_creation = user_data.get("accountCreation") if user_data else datetime.utcnow()
        weeks_since_creation = max(1, (datetime.utcnow() - account_creation).days / 7)
        total_sessions = analytics.get("total_sessions", 0)
        avg_sessions_per_week = total_sessions / weeks_since_creation
        
        # Update analytics
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$set": {
                    "login_consistency": login_consistency,
                    "avg_sessions_per_week": avg_sessions_per_week,
                    "last_updated": datetime.utcnow()
                }
            }
        )
        return True
    except Exception as e:
        logger.error(f"Error calculating weekly metrics for user {user_id}: {e}")
        return False

def get_quiz_response_time(user_id):
    """Get average quiz response time from quiz_results collection"""
    try:
        from database.models.mongoConnection import db
        
        # Get all quiz results for this user from quiz_results collection
        quiz_results = list(db["quiz_results"].find({"userID": user_id}))
        
        if not quiz_results:
            return 0
        
        total_time = 0
        response_count = 0
        
        for result in quiz_results:
            # Get completion time from quiz results
            completion_time = result.get("completionTime", 0)  # in seconds
            if completion_time > 0:
                total_time += completion_time
                response_count += 1
        
        avg_response_time = (total_time / response_count) if response_count > 0 else 0
        return avg_response_time / 60  # Convert to minutes
        
    except Exception as e:
        logger.error(f"Error getting quiz response time for user {user_id}: {e}")
        return 0

def update_quiz_metrics(user_id, organization_id):
    """Update quiz-related metrics"""
    try:
        avg_response_time = get_quiz_response_time(user_id)
        
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$set": {
                    "organizationID": organization_id,
                    "avg_response_time": avg_response_time,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return True
    except Exception as e:
        logger.error(f"Error updating quiz metrics for user {user_id}: {e}")
        return False

def finalize_session_on_logout(user_id, organization_id):
    """Finalize session data and sync all user analytics on logout"""
    try:
        # Skip tracking for security admins
        if _is_security_admin(user_id):
            return True
            
        # Get user data from users collection
        from database.models.users.users import get_user_by_userID
        user_data = get_user_by_userID(user_id)
        if not user_data:
            return False
            
        # Get active session from session tracking
        active_session = db["active_sessions"].find_one({"userID": user_id, "status": "active"})
        session_duration = 0
        if active_session:
            end_time = datetime.utcnow()
            start_time = active_session["start_time"]
            session_duration = (end_time - start_time).total_seconds() / 60
            
            # Mark session as completed
            db["active_sessions"].update_one(
                {"userID": user_id, "status": "active"},
                {"$set": {"status": "completed", "end_time": end_time}}
            )
        
        # Sync all analytics from user document to user_analytics collection
        analytics_update = {
            "userID": user_id,
            "organizationID": organization_id,
            "avg_response_time": user_data.get("avg_response_time", 0),
            "click_through_rate": user_data.get("click_through_rate", 0),
            "days_since_training": user_data.get("days_since_training", 0),
            "failed_simulations": user_data.get("failed_simulations", 0),
            "feedback_participation_rate": user_data.get("feedback_participation_rate", 0),
            "login_consistency": user_data.get("login_consistency", 0),
            "missed_trainings": user_data.get("missed_trainings", 0),
            "no_of_failed_quizzes": user_data.get("no_of_failed_quizzes", 0),
            "no_of_quizzes_passed": user_data.get("no_of_quizzes_passed", 0),
            "total_sessions": user_data.get("total_sessions", 0),
            "total_simulations": user_data.get("total_simulations", 0),
            "avg_sessions_per_week": user_data.get("avg_sessions_per_week", 0),
            "last_logout": datetime.utcnow(),
            "last_updated": datetime.utcnow()
        }
        
        # Add session duration if there was an active session
        if session_duration > 0:
            current_analytics = db[collectionName].find_one({"userID": user_id})
            if current_analytics:
                total_duration = current_analytics.get("total_session_duration", 0) + session_duration
                session_count = analytics_update["total_sessions"]
                avg_duration = total_duration / session_count if session_count > 0 else total_duration
            else:
                total_duration = session_duration
                avg_duration = session_duration
                
            analytics_update["total_session_duration"] = total_duration
            analytics_update["avg_session_duration"] = avg_duration
        
        # Update user_analytics collection with all data
        db[collectionName].update_one(
            {"userID": user_id},
            {"$set": analytics_update},
            upsert=True
        )
        
        return True
    except Exception as e:
        logger.error(f"Error finalizing session on logout for user {user_id}: {e}")
        return False
        
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$push": {"detailed_sessions": session_record},
                "$set": {
                    "organizationID": organization_id,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return True
    except Exception as e:
        logger.error(f"Error tracking detailed session for user {user_id}: {e}")
        return False

def track_training_progress(user_id, organization_id, training_data):
    """Track training module progress"""
    try:
        progress_record = {
            "module_id": training_data.get("module_id"),
            "module_name": training_data.get("module_name"),
            "completion_percentage": training_data.get("completion_percentage", 0),
            "time_spent_minutes": training_data.get("time_spent_minutes", 0),
            "started_at": training_data.get("started_at", datetime.utcnow()),
            "completed_at": training_data.get("completed_at"),
            "score": training_data.get("score"),
            "attempts": training_data.get("attempts", 1)
        }
        
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$push": {"training_progress": progress_record},
                "$set": {
                    "organizationID": organization_id,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return True
    except Exception as e:
        logger.error(f"Error tracking training progress for user {user_id}: {e}")
        return False

def track_security_events(user_id, organization_id, event_data):
    """Track security-related events and behaviors"""
    try:
        event_record = {
            "event_type": event_data.get("event_type"),  # phishing_click, suspicious_download, etc.
            "event_description": event_data.get("event_description"),
            "risk_level": event_data.get("risk_level", "LOW"),
            "timestamp": event_data.get("timestamp", datetime.utcnow()),
            "source_ip": event_data.get("source_ip"),
            "user_action": event_data.get("user_action"),
            "resolved": event_data.get("resolved", False)
        }
        
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$push": {"security_events": event_record},
                "$set": {
                    "organizationID": organization_id,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return True
    except Exception as e:
        logger.error(f"Error tracking security event for user {user_id}: {e}")
        return False

def update_comprehensive_metrics(user_id, organization_id):
    """Calculate comprehensive analytics metrics"""
    try:
        analytics = db[collectionName].find_one({"userID": user_id})
        if not analytics:
            return False
        
        # Calculate detailed session metrics
        detailed_sessions = analytics.get("detailed_sessions", [])
        if detailed_sessions:
            total_session_time = sum(s.get("duration_minutes", 0) for s in detailed_sessions)
            avg_session_duration = total_session_time / len(detailed_sessions)
            longest_session = max(s.get("duration_minutes", 0) for s in detailed_sessions)
        else:
            avg_session_duration = 0
            longest_session = 0
        
        # Calculate training metrics
        training_progress = analytics.get("training_progress", [])
        if training_progress:
            completed_modules = sum(1 for t in training_progress if t.get("completion_percentage", 0) >= 100)
            avg_completion_rate = sum(t.get("completion_percentage", 0) for t in training_progress) / len(training_progress)
            total_training_time = sum(t.get("time_spent_minutes", 0) for t in training_progress)
        else:
            completed_modules = 0
            avg_completion_rate = 0
            total_training_time = 0
        
        # Calculate security metrics
        security_events = analytics.get("security_events", [])
        high_risk_events = sum(1 for e in security_events if e.get("risk_level") == "HIGH")
        resolved_events = sum(1 for e in security_events if e.get("resolved", False))
        
        # Update comprehensive metrics
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$set": {
                    "comprehensive_metrics": {
                        "avg_session_duration_detailed": avg_session_duration,
                        "longest_session_minutes": longest_session,
                        "completed_training_modules": completed_modules,
                        "avg_training_completion_rate": avg_completion_rate,
                        "total_training_time_minutes": total_training_time,
                        "high_risk_security_events": high_risk_events,
                        "resolved_security_events": resolved_events,
                        "security_score": max(0, 100 - (high_risk_events * 10)),
                        "engagement_score": min(100, (avg_completion_rate * 0.4) + (avg_session_duration * 2)),
                        "last_calculated": datetime.utcnow()
                    },
                    "last_updated": datetime.utcnow()
                }
            }
        )
        return True
    except Exception as e:
        logger.error(f"Error updating comprehensive metrics for user {user_id}: {e}")
        return False

def start_time_tracking(user_id, organization_id, activity_type, activity_id=None):
    """Start tracking time for a specific activity (excludes SECURITYADMIN)"""
    try:
        # Skip tracking for security admins
        if _is_security_admin(user_id):
            return f"admin_skip_{datetime.utcnow().timestamp()}"
            
        time_record = {
            "tracking_id": f"{user_id}_{activity_type}_{datetime.utcnow().timestamp()}",
            "activity_type": activity_type,  # 'training', 'quiz', 'simulation', 'general'
            "activity_id": activity_id,  # module_id, quiz_id, etc.
            "start_time": datetime.utcnow(),
            "end_time": None,
            "duration_seconds": 0,
            "status": "active"
        }
        
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$push": {"time_tracking": time_record},
                "$set": {
                    "organizationID": organization_id,
                    "current_activity": time_record,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return time_record["tracking_id"]
    except Exception as e:
        logger.error(f"Error starting time tracking for user {user_id}: {e}")
        return None

def stop_time_tracking(user_id, tracking_id):
    """Stop tracking time for a specific activity (excludes SECURITYADMIN)"""
    try:
        # Skip tracking for security admins
        if _is_security_admin(user_id) or tracking_id.startswith("admin_skip_"):
            return 0
            
        end_time = datetime.utcnow()
        
        # Find the tracking record and calculate duration
        analytics = db[collectionName].find_one({"userID": user_id})
        if not analytics or "time_tracking" not in analytics:
            return False
        
        # Find the specific tracking record
        time_records = analytics["time_tracking"]
        for i, record in enumerate(time_records):
            if record.get("tracking_id") == tracking_id and record.get("status") == "active":
                start_time = record["start_time"]
                duration_seconds = (end_time - start_time).total_seconds()
                
                # Update the specific record
                result = db[collectionName].update_one(
                    {"userID": user_id, "time_tracking.tracking_id": tracking_id},
                    {
                        "$set": {
                            f"time_tracking.$.end_time": end_time,
                            f"time_tracking.$.duration_seconds": duration_seconds,
                            f"time_tracking.$.status": "completed",
                            "current_activity": None,
                            "last_updated": datetime.utcnow()
                        }
                    }
                )
                return duration_seconds
        
        return False
    except Exception as e:
        logger.error(f"Error stopping time tracking for user {user_id}: {e}")
        return False

def track_page_time(user_id, organization_id, page_path, time_spent_seconds):
    """Track time spent on specific pages (excludes SECURITYADMIN)"""
    try:
        # Skip tracking for security admins
        if _is_security_admin(user_id):
            return True
            
        page_time_record = {
            "page_path": page_path,
            "time_spent_seconds": time_spent_seconds,
            "timestamp": datetime.utcnow(),
            "date": datetime.utcnow().strftime("%Y-%m-%d")
        }
        
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$push": {"page_time_tracking": page_time_record},
                "$set": {
                    "organizationID": organization_id,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return True
    except Exception as e:
        logger.error(f"Error tracking page time for user {user_id}: {e}")
        return False

def track_daily_time_summary(user_id, organization_id):
    """Calculate and store daily time summary"""
    try:
        today = datetime.utcnow().strftime("%Y-%m-%d")
        analytics = db[collectionName].find_one({"userID": user_id})
        
        if not analytics:
            return False
        
        # Calculate time spent today
        time_records = analytics.get("time_tracking", [])
        page_times = analytics.get("page_time_tracking", [])
        
        # Total time from completed activities today
        today_activities = [r for r in time_records if r.get("start_time") and r["start_time"].strftime("%Y-%m-%d") == today and r.get("status") == "completed"]
        total_activity_time = sum(r.get("duration_seconds", 0) for r in today_activities)
        
        # Total page time today
        today_pages = [p for p in page_times if p.get("date") == today]
        total_page_time = sum(p.get("time_spent_seconds", 0) for p in today_pages)
        
        # Activity breakdown
        activity_breakdown = {}
        for record in today_activities:
            activity_type = record.get("activity_type", "general")
            activity_breakdown[activity_type] = activity_breakdown.get(activity_type, 0) + record.get("duration_seconds", 0)
        
        daily_summary = {
            "date": today,
            "total_time_seconds": total_activity_time + total_page_time,
            "total_time_minutes": (total_activity_time + total_page_time) / 60,
            "activity_time_seconds": total_activity_time,
            "page_browsing_time_seconds": total_page_time,
            "activity_breakdown": activity_breakdown,
            "sessions_today": len(set(r.get("tracking_id", "").split("_")[0] for r in today_activities)),
            "calculated_at": datetime.utcnow()
        }
        
        # Store or update daily summary
        result = db[collectionName].update_one(
            {"userID": user_id},
            {
                "$set": {
                    f"daily_time_summaries.{today}": daily_summary,
                    "last_daily_summary": daily_summary,
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        return daily_summary
    except Exception as e:
        logger.error(f"Error calculating daily time summary for user {user_id}: {e}")
        return False

def get_time_analytics(user_id, days_back=7):
    """Get comprehensive time analytics for a user"""
    try:
        analytics = db[collectionName].find_one({"userID": user_id})
        if not analytics:
            return None
        
        # Get recent time data
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
        
        time_records = analytics.get("time_tracking", [])
        recent_records = [r for r in time_records if r.get("start_time") and r["start_time"] > cutoff_date]
        
        # Calculate metrics
        total_time_seconds = sum(r.get("duration_seconds", 0) for r in recent_records if r.get("status") == "completed")
        avg_session_duration = total_time_seconds / len(recent_records) if recent_records else 0
        
        # Activity type breakdown
        activity_stats = {}
        for record in recent_records:
            activity_type = record.get("activity_type", "general")
            if activity_type not in activity_stats:
                activity_stats[activity_type] = {"count": 0, "total_time": 0}
            activity_stats[activity_type]["count"] += 1
            activity_stats[activity_type]["total_time"] += record.get("duration_seconds", 0)
        
        # Daily summaries
        daily_summaries = analytics.get("daily_time_summaries", {})
        
        return {
            "user_id": user_id,
            "period_days": days_back,
            "total_time_seconds": total_time_seconds,
            "total_time_minutes": total_time_seconds / 60,
            "total_time_hours": total_time_seconds / 3600,
            "avg_session_duration_seconds": avg_session_duration,
            "total_sessions": len(recent_records),
            "activity_breakdown": activity_stats,
            "daily_summaries": daily_summaries,
            "current_activity": analytics.get("current_activity"),
            "last_updated": analytics.get("last_updated")
        }
    except Exception as e:
        logger.error(f"Error getting time analytics for user {user_id}: {e}")
        return None