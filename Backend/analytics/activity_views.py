from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from database.models.user_activity_tracking import *
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def track_user_login(request):
    """Track user login"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        
        if not user_id or not organization_id:
            return Response({"error": "Missing user context"}, status=400)
        
        success = track_login(user_id, organization_id)
        
        if success:
            return Response({"message": "Login tracked successfully"})
        else:
            return Response({"error": "Failed to track login"}, status=500)
            
    except Exception as e:
        logger.error(f"Error tracking login: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def track_user_page_visit(request):
    """Track page visit"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        
        page_path = request.data.get('page_path')
        
        if not user_id or not page_path:
            return Response({"error": "Missing required data"}, status=400)
        
        success = track_page_visit(user_id, page_path)
        
        if success:
            return Response({"message": "Page visit tracked successfully"})
        else:
            return Response({"error": "Failed to track page visit"}, status=500)
            
    except Exception as e:
        logger.error(f"Error tracking page visit: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def track_user_session_duration(request):
    """Track session duration"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        
        duration_minutes = request.data.get('duration_minutes', 0)
        
        if not user_id:
            return Response({"error": "Missing user context"}, status=400)
        
        success = track_session_duration(user_id, duration_minutes)
        
        if success:
            return Response({"message": "Session duration tracked successfully"})
        else:
            return Response({"error": "Failed to track session duration"}, status=500)
            
    except Exception as e:
        logger.error(f"Error tracking session duration: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_user_activity_data(request):
    """Get activity data for current user"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        
        if not user_id:
            return Response({"error": "Missing user context"}, status=400)
        
        # Update all metrics before returning data
        update_all_metrics(user_id)
        
        activity = get_user_activity(user_id)
        
        if not activity:
            # Return default structure
            activity = {
                "userID": user_id,
                "total_sessions": 0,
                "login_consistency": 0,
                "click_through_rate": 0,
                "avg_sessions_per_week": 0,
                "avg_session_duration": 0,
                "avg_response_time": 0
            }
        
        # Remove MongoDB _id for JSON serialization
        if '_id' in activity:
            del activity['_id']
        
        return Response(activity)
        
    except Exception as e:
        logger.error(f"Error getting user activity: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_organization_activity_data(request):
    """Get activity data for entire organization (admin only)"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_role = user_data.get('role')
        organization_id = user_data.get('organizationID')
        
        if user_role != 'SECURITYADMIN':
            return Response({"error": "Insufficient permissions"}, status=403)
        
        if not organization_id:
            return Response({"error": "Missing organization context"}, status=400)
        
        # Auto-update analytics with real data first
        try:
            from . import auto_update
            auto_update.auto_update_analytics(request)
        except Exception as e:
            logger.warning(f"Failed to auto-update analytics: {e}")
        
        # Get all activity data for the organization
        activity_list = get_organization_activity(organization_id)
        
        # Remove MongoDB _id for JSON serialization
        for activity in activity_list:
            if '_id' in activity:
                del activity['_id']
        
        # Calculate organization-wide metrics
        total_users = len(activity_list)
        if total_users > 0:
            avg_sessions = sum(a.get('total_sessions', 0) for a in activity_list) / total_users
            avg_consistency = sum(a.get('login_consistency', 0) for a in activity_list) / total_users
            avg_click_through = sum(a.get('click_through_rate', 0) for a in activity_list) / total_users
            avg_session_duration = sum(a.get('avg_session_duration', 0) for a in activity_list) / total_users
            avg_response_time = sum(a.get('avg_response_time', 0) for a in activity_list) / total_users
            active_users = sum(1 for a in activity_list if a.get('total_sessions', 0) > 0)
        else:
            avg_sessions = avg_consistency = avg_click_through = avg_session_duration = avg_response_time = 0
            active_users = 0
        
        return Response({
            "organization_summary": {
                "total_employees": total_users,
                "active_users": active_users,
                "avg_total_sessions": round(avg_sessions, 2),
                "avg_login_consistency": round(avg_consistency * 100, 1),
                "avg_click_through_rate": round(avg_click_through, 2),
                "avg_session_duration": round(avg_session_duration, 2),
                "avg_quiz_response_time": round(avg_response_time, 2)
            },
            "user_activities": activity_list
        })
        
    except Exception as e:
        logger.error(f"Error getting organization activity: {e}")
        return Response({"error": "Internal server error"}, status=500)