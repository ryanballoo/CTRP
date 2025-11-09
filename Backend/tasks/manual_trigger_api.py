"""
Manual Risk Update Trigger API
For testing and manual risk score updates
"""
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from .risk_lifecycle_tasks import update_user_risk_score
from simulations.signals import emit_simulation_completed, emit_training_completed
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def manual_risk_update(request):
    """
    Manually trigger risk score update for testing
    
    POST /api/tasks/manual-risk-update/
    Body: {
        "userID": "USR-123",
        "trigger_source": "MANUAL",
        "simulation_data": {...}
    }
    """
    try:
        if request.user.role != "SECURITYADMIN":
            return Response({"error": "Admin access required"}, status=status.HTTP_403_FORBIDDEN)
        
        data = request.data
        user_id = data.get('userID')
        trigger_source = data.get('trigger_source', 'MANUAL')
        simulation_data = data.get('simulation_data')
        
        if not user_id:
            return Response({"error": "userID required"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Trigger async risk update
        task = update_user_risk_score.delay(user_id, trigger_source, simulation_data)
        
        return Response({
            "success": True,
            "task_id": task.id,
            "message": f"Manual risk update queued for user {user_id}"
        }, status=status.HTTP_202_ACCEPTED)
        
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def simulate_completion_event(request):
    """
    Simulate a completion event for testing
    
    POST /api/tasks/simulate-event/
    Body: {
        "event_type": "simulation" | "training",
        "userID": "USR-123",
        "simulation_id": "SIM-456",
        "result": {...}
    }
    """
    try:
        if request.user.role != "SECURITYADMIN":
            return Response({"error": "Admin access required"}, status=status.HTTP_403_FORBIDDEN)
        
        data = request.data
        event_type = data.get('event_type')
        user_id = data.get('userID')
        
        if not all([event_type, user_id]):
            return Response({"error": "event_type and userID required"}, status=status.HTTP_400_BAD_REQUEST)
        
        if event_type == "simulation":
            simulation_id = data.get('simulation_id', 'TEST-SIM')
            simulation_result = data.get('result', {
                'passed': False,
                'score': 65,
                'mistakes': 2,
                'time_taken': 120
            })
            
            # Emit simulation completion signal
            emit_simulation_completed(user_id, simulation_id, simulation_result)
            
            return Response({
                "success": True,
                "message": f"Simulation completion event emitted for user {user_id}"
            }, status=status.HTTP_200_OK)
            
        elif event_type == "training":
            training_module = data.get('training_module', 'Test Training')
            completion_data = data.get('result', {
                'completion_rate': 0.8,
                'score': 85,
                'passed': True
            })
            
            # Emit training completion signal
            emit_training_completed(user_id, training_module, completion_data)
            
            return Response({
                "success": True,
                "message": f"Training completion event emitted for user {user_id}"
            }, status=status.HTTP_200_OK)
        
        else:
            return Response({"error": "Invalid event_type"}, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)