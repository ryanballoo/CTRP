"""
ML Simulation Recommendations API
=================================

REST API endpoints for simulation recommendation functionality.
"""

from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from database.models.users import users as user_repo
from ..models.recommendations import simulation_recommender
from ..data.collectors import MLDataCollector
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_simulation_recommendations(request):
    """
    Get recommended simulations for a user
    
    POST /api/ml/recommendations/simulations/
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
        
        recommendations = simulation_recommender.recommend_simulations(user_behavior_data)
        
        return Response({
            "success": True,
            "userID": user_id,
            "recommended_simulations": recommendations,
            "total_recommendations": len(recommendations)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting simulation recommendations: {e}")
        return Response({"error": "Recommendation failed", "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def batch_recommendations(request):
    """
    Get bulk simulation recommendations
    
    POST /api/ml/recommendations/batch/
    Body: {"userIDs": ["USR-123", "USR-456"]}
    """
    try:
        if request.user.role != "SECURITYADMIN":
            return Response({"error": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)
        
        user_ids = request.data.get('userIDs', [])
        if not user_ids:
            return Response({"error": "userIDs list is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        results = []
        errors = []
        data_collector = MLDataCollector()
        
        for user_id in user_ids:
            try:
                user = user_repo.get_user_by_userID(user_id)
                if not user:
                    errors.append(f"User {user_id} not found")
                    continue
                
                if hasattr(request.user, 'organizationID') and user.get('organizationID') != request.user.organizationID:
                    errors.append(f"User {user_id} access denied - different organization")
                    continue
                
                user_behavior_data = data_collector.collect_user_data(user_id)
                recommendations = simulation_recommender.recommend_simulations(user_behavior_data)
                
                results.append({
                    "userID": user_id,
                    "recommended_simulations": recommendations
                })
                
            except Exception as e:
                errors.append(f"Error processing user {user_id}: {str(e)}")
        
        return Response({
            "success": True,
            "processed": len(results),
            "results": results,
            "errors": errors
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in batch recommendations: {e}")
        return Response({"error": "Batch recommendations failed", "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)