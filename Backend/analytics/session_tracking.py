from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from utils.jwt_auth import CustomJWTAuthentication
from database.models.mongoConnection import db
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def start_session(request):
    """Start tracking user session time"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        
        if not user_id:
            return Response({"error": "Missing user context"}, status=400)
        
        # Skip tracking for security admins
        user = db["users"].find_one({"userID": user_id})
        if user and user.get('role') == 'SECURITYADMIN':
            return Response({"message": "Session started", "session_id": "admin_skip"})
        
        session_id = f"{user_id}_{datetime.utcnow().timestamp()}"
        start_time = datetime.utcnow()
        
        # Store active session
        db["active_sessions"].update_one(
            {"userID": user_id},
            {
                "$set": {
                    "userID": user_id,
                    "organizationID": organization_id,
                    "session_id": session_id,
                    "start_time": start_time,
                    "last_activity": start_time,
                    "status": "active"
                }
            },
            upsert=True
        )
        
        return Response({"message": "Session started", "session_id": session_id})
        
    except Exception as e:
        logger.error(f"Error starting session: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def update_activity(request):
    """Update user activity timestamp"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        
        if not user_id:
            return Response({"error": "Missing user context"}, status=400)
        
        # Skip tracking for security admins
        user = db["users"].find_one({"userID": user_id})
        if user and user.get('role') == 'SECURITYADMIN':
            return Response({"message": "Activity updated"})
        
        # Update last activity time
        db["active_sessions"].update_one(
            {"userID": user_id, "status": "active"},
            {"$set": {"last_activity": datetime.utcnow()}}
        )
        
        return Response({"message": "Activity updated"})
        
    except Exception as e:
        logger.error(f"Error updating activity: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def end_session(request):
    """End user session and calculate duration"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        
        if not user_id:
            return Response({"error": "Missing user context"}, status=400)
        
        # Skip tracking for security admins
        user = db["users"].find_one({"userID": user_id})
        if user and user.get('role') == 'SECURITYADMIN':
            return Response({"message": "Session ended", "duration": 0})
        
        # Get active session
        session = db["active_sessions"].find_one({"userID": user_id, "status": "active"})
        if not session:
            return Response({"error": "No active session found"}, status=400)
        
        end_time = datetime.utcnow()
        start_time = session["start_time"]
        duration_seconds = (end_time - start_time).total_seconds()
        duration_minutes = duration_seconds / 60
        
        # Store completed session
        db["completed_sessions"].insert_one({
            "userID": user_id,
            "organizationID": session["organizationID"],
            "session_id": session["session_id"],
            "start_time": start_time,
            "end_time": end_time,
            "duration_seconds": duration_seconds,
            "duration_minutes": duration_minutes,
            "date": start_time.strftime("%Y-%m-%d")
        })
        
        # Update user analytics with real session duration
        current_analytics = db["user_analytics"].find_one({"userID": user_id})
        if current_analytics:
            total_duration = current_analytics.get("total_session_duration", 0) + duration_minutes
            total_sessions = current_analytics.get("total_sessions", 0) + 1
            avg_duration = total_duration / total_sessions
        else:
            total_duration = duration_minutes
            total_sessions = 1
            avg_duration = duration_minutes
        
        db["user_analytics"].update_one(
            {"userID": user_id},
            {
                "$set": {
                    "total_session_duration": total_duration,
                    "avg_session_duration": avg_duration,
                    "total_sessions": total_sessions,
                    "organizationID": session["organizationID"],
                    "last_updated": datetime.utcnow()
                }
            },
            upsert=True
        )
        
        # Mark session as completed
        db["active_sessions"].update_one(
            {"userID": user_id, "status": "active"},
            {"$set": {"status": "completed", "end_time": end_time}}
        )
        
        return Response({
            "message": "Session ended",
            "duration_minutes": round(duration_minutes, 2),
            "duration_seconds": round(duration_seconds, 2)
        })
        
    except Exception as e:
        logger.error(f"Error ending session: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_session_stats(request):
    """Get user session statistics"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        
        if not user_id:
            return Response({"error": "Missing user context"}, status=400)
        
        # Get completed sessions
        sessions = list(db["completed_sessions"].find({"userID": user_id}))
        
        if not sessions:
            return Response({
                "total_sessions": 0,
                "total_time_minutes": 0,
                "avg_session_duration": 0,
                "longest_session": 0,
                "sessions": []
            })
        
        total_time = sum(s["duration_minutes"] for s in sessions)
        avg_duration = total_time / len(sessions)
        longest_session = max(s["duration_minutes"] for s in sessions)
        
        return Response({
            "total_sessions": len(sessions),
            "total_time_minutes": round(total_time, 2),
            "avg_session_duration": round(avg_duration, 2),
            "longest_session": round(longest_session, 2),
            "sessions": [
                {
                    "date": s["date"],
                    "duration_minutes": round(s["duration_minutes"], 2),
                    "start_time": s["start_time"],
                    "end_time": s["end_time"]
                }
                for s in sessions[-10:]  # Last 10 sessions
            ]
        })
        
    except Exception as e:
        logger.error(f"Error getting session stats: {e}")
        return Response({"error": "Internal server error"}, status=500)