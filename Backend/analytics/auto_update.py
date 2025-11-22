from rest_framework.decorators import api_view
from rest_framework.response import Response
from database.models.mongoConnection import db
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
def auto_update_analytics(request):
    """Automatically update all analytics with real data from database"""
    try:
        print("Auto-updating analytics with real data...")
        
        # Get all users with analytics
        users_with_analytics = list(db["user_analytics"].find({}))
        updated_count = 0
        
        for analytics in users_with_analytics:
            user_id = analytics.get("userID")
            
            # Skip security admins
            user = db["users"].find_one({"userID": user_id})
            if user and user.get('role') == 'SECURITYADMIN':
                continue
            
            updates = {}
            
            # Calculate real quiz response time from quiz_results
            quiz_results = list(db["quiz_results"].find({"userID": user_id}))
            if quiz_results:
                total_time = 0
                valid_results = 0
                
                for result in quiz_results:
                    completion_time = result.get("completionTime", 0)
                    if completion_time > 0:
                        total_time += completion_time
                        valid_results += 1
                
                if valid_results > 0:
                    avg_response_time_minutes = (total_time / valid_results) / 60
                    updates["avg_response_time"] = avg_response_time_minutes
            
            # Calculate real session duration from completed_sessions if available
            completed_sessions = list(db["completed_sessions"].find({"userID": user_id}))
            if completed_sessions:
                total_duration = sum(s.get("duration_minutes", 0) for s in completed_sessions)
                avg_duration = total_duration / len(completed_sessions)
                updates["avg_session_duration"] = avg_duration
                updates["total_session_duration"] = total_duration
            
            # Update if we have changes
            if updates:
                updates["last_updated"] = datetime.utcnow()
                db["user_analytics"].update_one(
                    {"userID": user_id},
                    {"$set": updates}
                )
                updated_count += 1
                print(f"Updated analytics for user {user_id}")
        
        return Response({
            "success": True,
            "message": f"Updated analytics for {updated_count} users",
            "updated_count": updated_count
        })
        
    except Exception as e:
        logger.error(f"Error auto-updating analytics: {e}")
        return Response({"error": str(e)}, status=500)