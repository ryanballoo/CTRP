from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from database.models.user_analytics.user_analytics import finalize_session_on_logout
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def logout_user(request):
    """Handle user logout and finalize session analytics"""
    try:
        user_id = request.user.userID
        organization_id = getattr(request.user, 'organizationID', None)
        
        # Finalize session data in analytics
        if user_id and organization_id:
            finalize_session_on_logout(user_id, organization_id)
            logger.info(f"Session finalized for user {user_id} on logout")
        
        return Response({
            "message": "Logged out successfully",
            "success": True
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error during logout: {e}")
        return Response({
            "error": "Logout failed",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)