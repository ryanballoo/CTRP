from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from database.models.user_analytics import user_analytics as analytics_repo
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def track_login(request):
    """Track user login session"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        
        if not user_id or not organization_id:
            return Response({"error": "Missing user context"}, status=400)
        
        # Increment session count
        success = analytics_repo.increment_session_count(user_id, organization_id)
        
        if success:
            # Calculate weekly metrics
            analytics_repo.calculate_weekly_metrics(user_id, organization_id)
            return Response({"message": "Login tracked successfully"})
        else:
            return Response({"error": "Failed to track login"}, status=500)
            
    except Exception as e:
        logger.error(f"Error tracking login: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def track_page_visit(request):
    """Track page visits for click-through rate"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        
        page_path = request.data.get('page_path')
        
        if not all([user_id, organization_id, page_path]):
            return Response({"error": "Missing required data"}, status=400)
        
        success = analytics_repo.update_page_visit(user_id, organization_id, page_path)
        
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
def track_session_duration(request):
    """Track session duration"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        
        duration_minutes = request.data.get('duration_minutes', 0)
        
        if not user_id or not organization_id:
            return Response({"error": "Missing user context"}, status=400)
        
        success = analytics_repo.update_session_duration(user_id, organization_id, duration_minutes)
        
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
def get_user_analytics(request):
    """Get analytics data for current user"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        
        if not user_id:
            return Response({"error": "Missing user context"}, status=400)
        
        # Update quiz metrics before returning data
        analytics_repo.update_quiz_metrics(user_id, organization_id)
        
        analytics = analytics_repo.get_analytics_by_user(user_id)
        
        if not analytics:
            # Return default analytics structure
            analytics = {
                "userID": user_id,
                "organizationID": organization_id,
                "total_sessions": 0,
                "login_consistency": 0,
                "click_through_rate": 0,
                "avg_sessions_per_week": 0,
                "avg_session_duration": 0,
                "avg_response_time": 0
            }
        
        # Remove MongoDB _id for JSON serialization
        if '_id' in analytics:
            del analytics['_id']
        
        return Response(analytics)
        
    except Exception as e:
        logger.error(f"Error getting user analytics: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_organization_analytics(request):
    """Get analytics data for entire organization (admin only)"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_role = user_data.get('role')
        organization_id = user_data.get('organizationID')
        
        if user_role != 'SECURITYADMIN':
            return Response({"error": "Insufficient permissions"}, status=403)
        
        if not organization_id:
            return Response({"error": "Missing organization context"}, status=400)
        
        # Get analytics for organization employees only
        from database.models.users import users as user_repo
        org_users = user_repo.get_users_by_organization(organization_id)
        employee_ids = [user['userID'] for user in org_users if user.get('role') == 'EMPLOYEE']
        
        analytics_list = []
        for user_id in employee_ids:
            analytics = analytics_repo.get_analytics_by_user(user_id)
            if analytics:
                if '_id' in analytics:
                    del analytics['_id']
                # Add user info
                user_info = next((u for u in org_users if u['userID'] == user_id), {})
                analytics['userName'] = user_info.get('name', 'Unknown')
                analytics['userEmail'] = user_info.get('email', 'Unknown')
                analytics_list.append(analytics)
        
        # Calculate organization-wide metrics
        total_users = len(analytics_list)
        if total_users > 0:
            avg_sessions = sum(a.get('total_sessions', 0) for a in analytics_list) / total_users
            avg_consistency = sum(a.get('login_consistency', 0) for a in analytics_list) / total_users
            avg_click_through = sum(a.get('click_through_rate', 0) for a in analytics_list) / total_users
            avg_session_duration = sum(a.get('avg_session_duration', 0) for a in analytics_list) / total_users
            avg_response_time = sum(a.get('avg_response_time', 0) for a in analytics_list) / total_users
            
            # Calculate engagement metrics
            active_users = sum(1 for a in analytics_list if a.get('total_sessions', 0) > 0)
            high_engagement = sum(1 for a in analytics_list if a.get('avg_session_duration', 0) > 10)
        else:
            avg_sessions = avg_consistency = avg_click_through = avg_session_duration = avg_response_time = 0
            active_users = high_engagement = 0
        
        return Response({
            "organization_summary": {
                "total_employees": total_users,
                "active_users": active_users,
                "high_engagement_users": high_engagement,
                "avg_total_sessions": round(avg_sessions, 2),
                "avg_login_consistency": round(avg_consistency * 100, 1),
                "avg_click_through_rate": round(avg_click_through, 2),
                "avg_session_duration": round(avg_session_duration, 2),
                "avg_quiz_response_time": round(avg_response_time, 2)
            },
            "user_analytics": analytics_list
        })
        
    except Exception as e:
        logger.error(f"Error getting organization analytics: {e}")
        return Response({"error": "Internal server error"}, status=500)