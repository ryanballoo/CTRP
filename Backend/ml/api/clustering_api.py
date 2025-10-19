"""
ML Behavioral Clustering API
============================

REST API endpoints for user behavioral clustering functionality.
"""

from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from database.models.users import users as user_repo
from ..models.clustering import behavioral_clustering
from ..data.collectors import MLDataCollector
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def analyze_user_cluster(request):
    """
    Analyze user behavioral cluster
    
    POST /api/ml/clustering/analyze/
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
        
        cluster_result = behavioral_clustering.predict_cluster(user_behavior_data)
        
        return Response({
            "success": True,
            "userID": user_id,
            "cluster_analysis": cluster_result
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error analyzing user cluster: {e}")
        return Response({"error": "Cluster analysis failed", "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def batch_cluster_analysis(request):
    """
    Batch cluster analysis for multiple users
    
    POST /api/ml/clustering/batch/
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
                cluster_result = behavioral_clustering.predict_cluster(user_behavior_data)
                
                results.append({
                    "userID": user_id,
                    "cluster_analysis": cluster_result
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
        logger.error(f"Error in batch cluster analysis: {e}")
        return Response({"error": "Batch cluster analysis failed", "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_cluster_insights(request):
    """
    Get cluster characteristics and insights
    
    GET /api/ml/clustering/insights/
    """
    try:
        if request.user.role != "SECURITYADMIN":
            return Response({"error": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)
        
        cluster_characteristics = behavioral_clustering.get_cluster_characteristics()
        
        return Response({
            "success": True,
            "cluster_insights": cluster_characteristics,
            "model_status": {
                "is_trained": behavioral_clustering.is_trained,
                "optimal_clusters": behavioral_clustering.optimal_clusters
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting cluster insights: {e}")
        return Response({"error": "Failed to retrieve cluster insights", "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def train_clustering_models(request):
    """
    Train clustering models
    
    POST /api/ml/clustering/train/
    Body: {"use_existing_data": true}
    """
    try:
        if request.user.role != "SECURITYADMIN":
            return Response({"error": "Insufficient permissions"}, status=status.HTTP_403_FORBIDDEN)
        
        data_collector = MLDataCollector()
        training_data = data_collector.prepare_training_data(organization_id=getattr(request.user, 'organizationID', None))
        
        if not training_data:
            return Response({"error": "No training data available"}, status=status.HTTP_400_BAD_REQUEST)
        
        training_results = behavioral_clustering.train_clustering_models(training_data)
        behavioral_clustering.save_models()
        
        return Response({
            "success": True,
            "message": "Clustering models trained successfully",
            "training_results": training_results,
            "training_samples": len(training_data)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error training clustering models: {e}")
        return Response({"error": "Clustering model training failed", "message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)