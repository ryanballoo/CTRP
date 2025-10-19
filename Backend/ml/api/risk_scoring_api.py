"""
ML Risk Scoring API Integration
===============================

REST API endpoints for ML-based risk scoring functionality.
Integrates the ML risk scoring ensemble with Django backend.
"""

from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from database.models.users import users as user_repo
from database.models.risk_scores import risk_scores as risk_repo
from database.models.simulations.simulations import getSimulationByID
from ..models.risk_scoring import risk_scoring_ensemble
from ..data.collectors import MLDataCollector
import uuid
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def predict_user_risk(request):
    """
    Predict risk score for a specific user using ML ensemble
    
    POST /api/ml/risk/predict/
    Body: {
        "userID": "USR-123",
        "simulationID": "SIM-456" (optional)
    }
    """
    try:
        data = request.data
        user_id = data.get('userID')
        simulation_id = data.get('simulationID', 'ML-PREDICTION')
        
        if not user_id:
            return Response({
                "error": "userID is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get user data
        user = user_repo.get_user_by_userID(user_id)
        if not user:
            return Response({
                "error": "User not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check organizationID access
        if hasattr(request.user, 'organizationID') and user.get('organizationID') != request.user.organizationID:
            return Response({
                "error": "Access denied - different organization"
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Collect user behavior data
        data_collector = MLDataCollector()
        user_behavior_data = data_collector.collect_user_data(user_id)
        
        # Get ML prediction
        prediction = risk_scoring_ensemble.predict_risk(user_behavior_data)
        
        # Store risk score in database
        risk_id = f"RISK-ML-{uuid.uuid4().hex[:8].upper()}"
        risk_repo.create_risk_score(
            riskID=risk_id,
            userID=user_id,
            simulationID=simulation_id,
            department=user.get('department', 'Unknown'),
            score=prediction['risk_score'] * 100,  # Convert to 0-100 scale
            riskLevel=prediction['risk_level'],
            flagged=prediction['risk_level'] == 'HIGH'
        )
        
        return Response({
            "success": True,
            "riskID": risk_id,
            "prediction": prediction,
            "user": {
                "userID": user_id,
                "department": user.get('department'),
                "role": user.get('role')
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error predicting user risk: {e}")
        return Response({
            "error": "Risk prediction failed",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def batch_risk_assessment(request):
    """
    Batch risk assessment for multiple users
    
    POST /api/ml/risk/batch/
    Body: {
        "userIDs": ["USR-123", "USR-456"],
        "simulationID": "SIM-789" (optional)
    }
    """
    try:
        # Only admins can perform batch assessments
        if request.user.role != "SECURITYADMIN":
            return Response({
                "error": "Insufficient permissions"
            }, status=status.HTTP_403_FORBIDDEN)
        
        data = request.data
        user_ids = data.get('userIDs', [])
        simulation_id = data.get('simulationID', 'ML-BATCH-ASSESSMENT')
        
        if not user_ids:
            return Response({
                "error": "userIDs list is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        results = []
        errors = []
        data_collector = MLDataCollector()
        
        for user_id in user_ids:
            try:
                # Get user data
                user = user_repo.get_user_by_userID(user_id)
                if not user:
                    errors.append(f"User {user_id} not found")
                    continue
                
                # Check organizationID access
                if hasattr(request.user, 'organizationID') and user.get('organizationID') != request.user.organizationID:
                    errors.append(f"User {user_id} access denied - different organization")
                    continue
                
                # Collect behavior data and predict
                user_behavior_data = data_collector.collect_user_data(user_id)
                prediction = risk_scoring_ensemble.predict_risk(user_behavior_data)
                
                # Store risk score
                risk_id = f"RISK-ML-{uuid.uuid4().hex[:8].upper()}"
                risk_repo.create_risk_score(
                    riskID=risk_id,
                    userID=user_id,
                    simulationID=simulation_id,
                    department=user.get('department', 'Unknown'),
                    score=prediction['risk_score'] * 100,
                    riskLevel=prediction['risk_level'],
                    flagged=prediction['risk_level'] == 'HIGH'
                )
                
                results.append({
                    "userID": user_id,
                    "riskID": risk_id,
                    "risk_score": prediction['risk_score'],
                    "risk_level": prediction['risk_level'],
                    "confidence": prediction['confidence']
                })
                
            except Exception as e:
                errors.append(f"Error processing user {user_id}: {str(e)}")
        
        return Response({
            "success": True,
            "processed": len(results),
            "errors": len(errors),
            "results": results,
            "error_details": errors
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in batch risk assessment: {e}")
        return Response({
            "error": "Batch assessment failed",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def train_risk_models(request):
    """
    Train/retrain ML risk scoring models
    
    POST /api/ml/risk/train/
    Body: {
        "use_existing_data": true,
        "training_data": [...] (optional custom training data)
    }
    """
    try:
        # Only admins can train models
        if request.user.role != "SECURITYADMIN":
            return Response({
                "error": "Insufficient permissions"
            }, status=status.HTTP_403_FORBIDDEN)
        
        data = request.data
        use_existing_data = data.get('use_existing_data', True)
        custom_training_data = data.get('training_data', [])
        
        # Prepare training data - filter by organizationID
        if use_existing_data:
            data_collector = MLDataCollector()
            training_data = data_collector.prepare_training_data(organization_id=getattr(request.user, 'organizationID', None))
        else:
            training_data = custom_training_data
        
        if not training_data:
            return Response({
                "error": "No training data available"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Train the ensemble
        training_results = risk_scoring_ensemble.train(training_data)
        
        # Save trained models
        risk_scoring_ensemble.save_models()
        
        return Response({
            "success": True,
            "message": "Models trained successfully",
            "training_results": training_results,
            "training_samples": len(training_data)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error training risk models: {e}")
        return Response({
            "error": "Model training failed",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_risk_history(request):
    """
    Get risk score history for a user
    
    GET /api/ml/risk/history/?userID=USR-123
    """
    try:
        user_id = request.query_params.get('userID')
        
        if not user_id:
            return Response({
                "error": "userID parameter is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user exists
        user = user_repo.get_user_by_userID(user_id)
        if not user:
            return Response({
                "error": "User not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check organizationID access
        if hasattr(request.user, 'organizationID') and user.get('organizationID') != request.user.organizationID:
            return Response({
                "error": "Access denied - different organization"
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Get risk history
        risk_history = risk_repo.get_risks_by_user(user_id)
        
        return Response({
            "success": True,
            "userID": user_id,
            "risk_history": risk_history,
            "total_assessments": len(risk_history)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting risk history: {e}")
        return Response({
            "error": "Failed to retrieve risk history",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_model_status(request):
    """
    Get ML model training status and performance metrics
    
    GET /api/ml/risk/status/
    """
    try:
        # Only admins can view model status
        if request.user.role != "SECURITYADMIN":
            return Response({
                "error": "Insufficient permissions"
            }, status=status.HTTP_403_FORBIDDEN)
        
        return Response({
            "success": True,
            "model_status": {
                "is_trained": risk_scoring_ensemble.is_trained,
                "feature_count": len(risk_scoring_ensemble.feature_names),
                "feature_names": risk_scoring_ensemble.feature_names,
                "model_weights": risk_scoring_ensemble.weights,
                "available_models": list(risk_scoring_ensemble.models.keys())
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting model status: {e}")
        return Response({
            "error": "Failed to retrieve model status",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def comprehensive_risk_assessment(request):
    """
    Comprehensive risk assessment combining ML, behavioral, and historical analysis
    
    POST /api/ml/risk/comprehensive/
    Body: {
        "userID": "USR-123",
        "include_recommendations": true
    }
    """
    try:
        from ..services.risk_integration_service import risk_integration_service
        
        data = request.data
        user_id = data.get('userID')
        
        if not user_id:
            return Response({
                "error": "userID is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get user data and check organizationID
        user = user_repo.get_user_by_userID(user_id)
        if not user:
            return Response({
                "error": "User not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        if hasattr(request.user, 'organizationID') and user.get('organizationID') != request.user.organizationID:
            return Response({
                "error": "Access denied - different organization"
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Get comprehensive risk assessment
        assessment = risk_integration_service.assess_comprehensive_risk(user_id)
        
        return Response(assessment, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in comprehensive risk assessment: {e}")
        return Response({
            "error": "Comprehensive assessment failed",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def assess_simulation_impact(request):
    """
    Assess how simulation results impact user risk scores
    
    POST /api/ml/risk/simulation-impact/
    Body: {
        "userID": "USR-123",
        "simulationID": "SIM-456",
        "simulation_result": {
            "passed": false,
            "score": 65,
            "time_taken": 120,
            "mistakes": 3
        }
    }
    """
    try:
        data = request.data
        user_id = data.get('userID')
        simulation_id = data.get('simulationID')
        simulation_result = data.get('simulation_result', {})
        
        if not user_id or not simulation_id:
            return Response({
                "error": "userID and simulationID are required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get user data
        user = user_repo.get_user_by_userID(user_id)
        if not user:
            return Response({
                "error": "User not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check organizationID access
        if hasattr(request.user, 'organizationID') and user.get('organizationID') != request.user.organizationID:
            return Response({
                "error": "Access denied - different organization"
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Calculate risk impact based on simulation performance
        passed = simulation_result.get('passed', False)
        score = simulation_result.get('score', 0)
        mistakes = simulation_result.get('mistakes', 0)
        
        # Risk calculation based on simulation performance
        base_risk = 50.0  # Medium baseline
        
        if not passed:
            base_risk += 20  # Failed simulation increases risk
        
        if score < 60:
            base_risk += 15  # Low score increases risk
        elif score > 85:
            base_risk -= 10  # High score decreases risk
        
        if mistakes > 2:
            base_risk += 10  # Multiple mistakes increase risk
        
        # Normalize to 0-100 range
        final_risk_score = max(0, min(100, base_risk))
        
        # Determine risk level
        if final_risk_score >= 70:
            risk_level = "HIGH"
        elif final_risk_score >= 40:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        # Store simulation-based risk assessment
        risk_id = f"RISK-SIM-{uuid.uuid4().hex[:8].upper()}"
        risk_repo.create_risk_score(
            riskID=risk_id,
            userID=user_id,
            simulationID=simulation_id,
            department=user.get('department', 'Unknown'),
            score=final_risk_score,
            riskLevel=risk_level,
            flagged=risk_level == "HIGH"
        )
        
        # Generate recommendations based on simulation performance
        recommendations = []
        if not passed:
            recommendations.append("Review simulation content and retake training")
        if score < 70:
            recommendations.append("Additional security awareness training recommended")
        if mistakes > 2:
            recommendations.append("Focus on areas with frequent mistakes")
        
        return Response({
            "success": True,
            "riskID": risk_id,
            "simulation_impact": {
                "userID": user_id,
                "simulationID": simulation_id,
                "risk_score": final_risk_score,
                "risk_level": risk_level,
                "performance_factors": {
                    "passed": passed,
                    "score": score,
                    "mistakes": mistakes
                },
                "recommendations": recommendations
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error assessing simulation impact: {e}")
        return Response({
            "error": "Simulation impact assessment failed",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)