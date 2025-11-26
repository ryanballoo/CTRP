from database.models.training_metrics.training_metrics import sync_metrics_to_user_collection
from database.models.user_analytics.user_analytics import finalize_session_on_logout
from database.models.users.users import get_all_users
from database.models.mongoConnection import db

def sync_all_data():
    """Synchronously sync all data from training_metrics and user_analytics to users collection"""
    try:
        print("Starting data synchronization...")
        
        # Sync training metrics to users collection
        print("Syncing training metrics...")
        sync_metrics_to_user_collection()
        
        # Sync user analytics for all users
        print("Syncing user analytics...")
        users = get_all_users()
        for user in users:
            user_id = user.get("userID")
            org_id = user.get("organizationID")
            if user_id and org_id:
                sync_user_analytics_to_users(user_id, org_id)
        
        print("Data synchronization completed successfully")
        return True
        
    except Exception as e:
        print(f"Error during data synchronization: {e}")
        return False

def sync_user_analytics_to_users(user_id, organization_id):
    """Sync user analytics data to users collection"""
    try:
        # Get analytics data
        analytics = db["user_analytics"].find_one({"userID": user_id})
        if not analytics:
            return True
        
        # Prepare update data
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
        
        # Update users collection
        db["users"].update_one(
            {"userID": user_id},
            {"$set": update_data}
        )
        
        return True
        
    except Exception as e:
        print(f"Error syncing analytics for user {user_id}: {e}")
        return False

if __name__ == "__main__":
    sync_all_data()