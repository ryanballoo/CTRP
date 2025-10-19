"""
ML Anomaly Detection API
========================

REST API endpoints for anomaly detection functionality.
"""

from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from database.models.users import users as user_repo
from ..models.anomaly import anomaly_detector
from ..data.collectors import MLDataCollector
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def detect_anomaly(request):
    """
    Detect if user behavior is anomalous
    
    POST /api/ml/anomaly/detect/
    Body: {"userID": "USR-123"}
    """
    try:
        user_id = request.data.get('userID')
        if not user_id:
            return Response({"error": "userID is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        user = user_repo.get_user_by_userID(user_id)
        if not user:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
        
        # Check organizationID access
        if hasattr(request.user, 'organizationID') and user.get('organizationID') != request.user.organizationID:
            return Response({"error": "Access denied - different organization"}, status=status.HTTP_403_FORBIDDEN)
        
        data_collector = MLDataCollector()
        user_behavior_data = data_collector.collect_user_data(user_id)
        
        anomaly_result = anomaly_detector.detect_anomaly(user_behavior_data)
        
        return Response({
            "success": True,
            "userID": user_id,
            "anomaly_detection": anomaly_result
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error detecting anomaly: {e}")
        return Response({"error": "Anomaly detection failed", "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_anomaly_alerts(request):
    """
    Get recent anomaly alerts
    
    GET /api/ml/anomaly/alerts/
    """
    try:
        if request.user.role != "SECURITYADMIN":
            return Response({"error": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)
        
        # Mock implementation - would integrate with actual alert system
        alerts = []
        
        return Response({
            "success": True,
            "alerts": alerts,
            "total_alerts": len(alerts)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting anomaly alerts: {e}")
        return Response({"error": "Failed to retrieve anomaly alerts", "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def train_anomaly_model(request):
    """
    Train anomaly detection model
    
    POST /api/ml/anomaly/train/
    Body: {"use_existing_data": true}
    """
    try:
        if request.user.role != "SECURITYADMIN":
            return Response({"error": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)
        
        # Get all users in organization for training
        from database.models.users import users as user_repo
        all_users = user_repo.get_all_users()
        
        # Filter by organization if available
        admin_org = getattr(request.user, 'organizationID', None)
        if admin_org:
            org_users = [u for u in all_users if u.get('organizationID') == admin_org]
        else:
            org_users = all_users
        
        user_ids = [u['userID'] for u in org_users]
        
        if len(user_ids) < 5:
            return Response({"error": "Not enough users for training (minimum 5 required)"}, status=status.HTTP_400_BAD_REQUEST)
        
        training_results = anomaly_detector.train(user_ids)
        anomaly_detector.save_model()
        
        return Response({
            "success": True,
            "message": "Anomaly detection model trained successfully",
            "training_results": training_results
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error training anomaly model: {e}")
        return Response({"error": "Anomaly model training failed", "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)