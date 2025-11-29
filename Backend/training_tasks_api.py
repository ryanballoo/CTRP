#!/usr/bin/env python
"""
Training Tasks API - Trigger background tasks
"""

from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from tasks import (
    train_ml_models_task, 
    process_simulation_assignment, 
    calculate_risk_scores_batch,
    send_training_notification
)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def trigger_ml_training(request):
    """Trigger ML model training in background"""
    if request.user.role != "SECURITYADMIN":
        return Response({"error": "Admin access required"}, status=403)
    
    # Start training task
    task = train_ml_models_task.delay()
    
    return Response({
        "success": True,
        "task_id": task.id,
        "message": "ML training started in background"
    })

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def assign_simulation(request):
    """Assign simulation to users"""
    if request.user.role != "SECURITYADMIN":
        return Response({"error": "Admin access required"}, status=403)
    
    simulation_id = request.data.get('simulation_id')
    user_ids = request.data.get('user_ids', [])
    
    if not simulation_id or not user_ids:
        return Response({"error": "simulation_id and user_ids required"}, status=400)
    
    # Start assignment task
    task = process_simulation_assignment.delay(simulation_id, user_ids)
    
    return Response({
        "success": True,
        "task_id": task.id,
        "message": f"Simulation assignment started for {len(user_ids)} users"
    })

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def batch_risk_calculation(request):
    """Calculate risk scores for multiple users"""
    if request.user.role != "SECURITYADMIN":
        return Response({"error": "Admin access required"}, status=403)
    
    user_ids = request.data.get('user_ids', [])
    
    if not user_ids:
        return Response({"error": "user_ids required"}, status=400)
    
    # Start risk calculation task
    task = calculate_risk_scores_batch.delay(user_ids)
    
    return Response({
        "success": True,
        "task_id": task.id,
        "message": f"Risk calculation started for {len(user_ids)} users"
    })

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_task_status(request, task_id):
    """Get status of a background task"""
    from celery.result import AsyncResult
    from tasks import app
    
    result = AsyncResult(task_id, app=app)
    
    return Response({
        "task_id": task_id,
        "status": result.status,
        "result": result.result if result.ready() else None,
        "ready": result.ready()
    })