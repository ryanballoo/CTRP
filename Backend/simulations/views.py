from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
import time
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from database.models.simulations.simulations import getSimulationByID, createSimulation, deleteSimulation
from database.models.simulation_assignments.simulation_assignments import create_assignment, get_all_assignments
from .tasks import run_simulation_task
from utils.jwt_auth import CustomJWTAuthentication  # <-- new import

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def trigger_simulation(request):
    # Only security admins can trigger simulations
    if request.user.role != "SECURITYADMIN":
        return Response({"error": "Only security admins can trigger simulations"}, status=status.HTTP_403_FORBIDDEN)
    
    data = request.data
    simType = data.get("type")
    targetUsers = data.get("targetUsers", [])
    
    # Check organizationID for all target users
    from database.models.users import users as user_repo
    admin_org = getattr(request.user, 'organizationID', None)
    if admin_org:
        for user_id in targetUsers:
            user = user_repo.get_user_by_userID(user_id)
            if not user or user.get('organizationID') != admin_org:
                return Response({"error": f"Access denied for user {user_id} - different organization"}, status=status.HTTP_403_FORBIDDEN)
    
    # Auto-generate simulation ID if not provided
    simID = data.get("simulationID")
    if not simID:
        timestamp = int(time.time())
        simID = f"SIM-{simType.upper()}-{timestamp}"

    # Ensure simulation exists
    sim = getSimulationByID(simID)
    if not sim:
        createSimulation(simID, simType)

    # Create assignment
    assignment_id = create_assignment(
        simulationID=simID,
        targetUsers=targetUsers,
        createdBy=request.user.user_id,
        launchTime=datetime.utcnow()
    )

    # Trigger Celery task for background processing
    run_simulation_task.delay(simID, targetUsers)
    
    return Response({"message": "Simulation triggered", "assignment_id": assignment_id}, status=status.HTTP_201_CREATED)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def assign_simulation(request):
    # Only security admins can assign simulations
    if request.user.role != "SECURITYADMIN":
        return Response({"error": "Only security admins can assign simulations"}, status=status.HTTP_403_FORBIDDEN)
    
    data = request.data
    simType = data.get("type", "GENERAL")
    targetUsers = data.get("targetUsers", [])
    launchTime = datetime.utcnow()
    
    # Check organizationID for all target users
    from database.models.users import users as user_repo
    admin_org = getattr(request.user, 'organizationID', None)
    if admin_org:
        for user_id in targetUsers:
            user = user_repo.get_user_by_userID(user_id)
            if not user or user.get('organizationID') != admin_org:
                return Response({"error": f"Access denied for user {user_id} - different organization"}, status=status.HTTP_403_FORBIDDEN)
    
    # Auto-generate simulation ID if not provided
    simID = data.get("simulationID")
    if not simID:
        timestamp = int(time.time())
        simID = f"SIM-{simType.upper()}-{timestamp}"

    assignment_id = create_assignment(
        simulationID=simID,
        targetUsers=targetUsers,
        createdBy=request.user.user_id,
        launchTime=launchTime
    )

    return Response({"message": "Simulation assigned", "assignment_id": assignment_id}, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def track_simulation(request):
    simID = request.query_params.get("simulationID")

    if simID:
        from database.models.simulation_assignments.simulation_assignments import get_assignments_by_simulation
        assignments = get_assignments_by_simulation(simID)
    else:
        assignments = get_all_assignments()

    return Response({"assignments": assignments}, status=status.HTTP_200_OK)


@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def save_simulation_draft(request, simulation_id):
    """Save simulation as draft without launching"""
    try:
        # Validate user role
        if not hasattr(request.user, 'role') or request.user.role != "SECURITYADMIN":
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)

        # Get simulation details
        from database.models.simulations.simulations import getSimulationByID, save_simulation_as_draft
        
        simulation = getSimulationByID(simulation_id)
        if not simulation:
            return Response({
                'success': False,
                'message': 'Simulation not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Parse draft parameters from request
        draft_params = request.data if request.data else {}
        
        # Get targeting information
        target_users = draft_params.get('target_users', [])
        target_departments = draft_params.get('target_departments', [])
        urgency_level = draft_params.get('urgency_level', 'medium')
        
        # Get generated content from simulation
        generated_content = simulation.get('generatedContent', {})
        
        # Save as draft
        success = save_simulation_as_draft(
            simulation_id,
            generated_content,
            target_users,
            target_departments,
            urgency_level
        )
        
        if success:
            return Response({
                'success': True,
                'message': 'Simulation saved as draft successfully',
                'simulationID': simulation_id,
                'status': 'DRAFT',
                'target_users': target_users,
                'target_departments': target_departments,
                'urgency_level': urgency_level
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'message': 'Failed to save simulation as draft'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error saving simulation {simulation_id} as draft: {str(e)}")
        return Response({
            'success': False,
            'message': f'Failed to save draft: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def delete_simulation(request, simulation_id):
    """SECURITYADMIN-only simulation deletion"""
    try:
        # Validate user role - only security admins can delete simulations
        if not hasattr(request.user, 'role') or request.user.role != "SECURITYADMIN":
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)

        # Check if simulation exists
        simulation = getSimulationByID(simulation_id)
        if not simulation:
            return Response({
                'success': False,
                'message': 'Simulation not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get simulation name for response message
        simulation_name = simulation.get('simulationID', simulation_id)
        
        # Check organization access - admins can only delete simulations from their organization
        admin_org = getattr(request.user, 'organizationID', None)
        simulation_org = simulation.get('organizationID')
        
        if admin_org and simulation_org and admin_org != simulation_org:
            return Response({
                "success": False,
                "error": "Access denied - can only delete simulations from your organization"
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Delete the simulation
        success = deleteSimulation(simulation_id)
        
        if success:
            return Response({
                'success': True,
                'message': f"Simulation '{simulation_name}' deleted successfully"
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'success': False,
                'message': 'Failed to delete simulation'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error deleting simulation {simulation_id}: {str(e)}")
        return Response({
            'success': False,
            'message': f'Failed to delete simulation: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@csrf_exempt
def vps_mark_simulation_sent(request, simulation_id):
    """VPS-specific endpoint to mark simulation as sent using X-Auth-Token header"""
    import logging
    from django.conf import settings
    from datetime import datetime, timezone
    
    logger = logging.getLogger(__name__)
    
    try:
        # Extract X-Auth-Token header (Django converts X-Auth-Token to HTTP_X_AUTH_TOKEN)
        auth_token = request.META.get('HTTP_X_AUTH_TOKEN', '') or request.headers.get('X-Auth-Token', '')
        expected_token = getattr(settings, 'SIMULATION_UPDATE_TOKEN', 'cybernest-secure-update-key-2025')
        
        # Validate token against settings
        if not auth_token or auth_token != expected_token:
            logger.warning(f"VPS unauthorized: Token='{auth_token}' Expected='{expected_token}'")
            return Response({
                "error": f"Unauthorized: Missing token" if not auth_token else f"Invalid token"
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Log the request for security monitoring
        request_metadata = request.data if request.data else {}
        logger.info(f"VPS notification: simulation {simulation_id} marked as sent. Metadata: {request_metadata}")
        
        # Check if simulation exists
        simulation = getSimulationByID(simulation_id)
        if not simulation:
            logger.error(f"VPS notification failed: simulation {simulation_id} not found")
            return Response({
                "error": "Simulation not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Import the MongoDB update function
        from database.models.simulations.simulations import updateSimulation
        
        # Update simulation with sent status and timestamp
        from django.utils import timezone as django_timezone
        now_timestamp = django_timezone.now().isoformat()
        
        update_fields = {
            "generationData.sent": True,  # Boolean flag for sent status
            "generationData.status": "sent",  # Status string
            "generationData.sentAt": now_timestamp,
            "sent": True,  # Also set top-level sent flag
            "sentAt": now_timestamp,
            "updatedAt": now_timestamp
        }
        
        # Add VPS metadata if provided
        if request_metadata:
            update_fields["generationData.vpsMetadata"] = request_metadata
        
        success = updateSimulation(simulation_id, update_fields)
        
        if success:
            logger.info(f"✅ VPS successfully marked simulation {simulation_id} as sent")
            return Response({
                "message": "Simulation marked as sent",
                "simulationID": simulation_id,
                "status": "sent",
                "timestamp": update_fields["generationData.sentAt"]
            }, status=status.HTTP_200_OK)
        else:
            logger.error(f"❌ VPS failed to update simulation {simulation_id}")
            return Response({
                "error": "Failed to update simulation"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        logger.error(f"❌ VPS notification error for simulation {simulation_id}: {str(e)}")
        return Response({
            "error": "Internal server error"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@csrf_exempt
def vps_campaign_callback(request, simulation_id):
    """
    VPS Campaign Completion Callback Endpoint
    
    This endpoint receives callbacks from the VPS when a campaign is completed.
    The VPS sends status updates about the campaign execution including:
    - Completion status (success/failed/partial)
    - Email delivery statistics
    - Error messages if any
    - Execution metadata
    """
    import logging
    from django.utils import timezone
    from django.conf import settings
    
    logger = logging.getLogger(__name__)
    
    try:
        # Extract authentication token (same as other VPS endpoints)
        auth_token = request.META.get('HTTP_X_AUTH_TOKEN', '') or request.headers.get('X-Auth-Token', '')
        expected_token = getattr(settings, 'SIMULATION_UPDATE_TOKEN', 'cybernest-secure-update-key-2025')
        
        # Validate token
        if not auth_token or auth_token != expected_token:
            logger.warning(f"VPS Campaign Callback unauthorized: simulation {simulation_id}")
            return Response({
                "error": "Unauthorized: Invalid or missing token"
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Parse the callback data
        callback_data = request.data
        logger.info(f"VPS Campaign Callback received for simulation {simulation_id}: {callback_data}")
        
        # Check if simulation exists
        simulation = getSimulationByID(simulation_id)
        if not simulation:
            logger.error(f"VPS Campaign Callback failed: simulation {simulation_id} not found")
            return Response({
                "error": "Simulation not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Extract callback information
        campaign_status = callback_data.get('status', 'unknown')
        completion_time = callback_data.get('completed_at', timezone.now().isoformat())
        success_count = callback_data.get('success_count', 0)
        failed_count = callback_data.get('failed_count', 0)
        total_count = callback_data.get('total_count', 0)
        error_message = callback_data.get('error_message')
        execution_time = callback_data.get('execution_time_seconds')
        
        # Import the MongoDB update function
        from database.models.simulations.simulations import updateSimulation
        
        # Prepare update fields for campaign completion
        update_fields = {
            "campaignData.status": campaign_status,
            "campaignData.completedAt": completion_time,
            "campaignData.statistics": {
                "successCount": success_count,
                "failedCount": failed_count,
                "totalCount": total_count
            },
            "campaignData.vpsCallback": {
                "receivedAt": timezone.now().isoformat(),
                "rawData": callback_data
            },
            "status": campaign_status,  # Top-level status
            "updatedAt": timezone.now().isoformat()
        }
        
        # Add error information if campaign failed
        if error_message:
            update_fields["campaignData.errorMessage"] = error_message
            
        # Add execution time if provided
        if execution_time:
            update_fields["campaignData.executionTimeSeconds"] = execution_time
        
        # Update the simulation with campaign completion data
        success = updateSimulation(simulation_id, update_fields)
        
        if success:
            logger.info(f"✅ VPS Campaign Callback processed successfully for simulation {simulation_id}")
            return Response({
                "message": "Campaign callback processed successfully",
                "simulationID": simulation_id,
                "campaignStatus": campaign_status,
                "statistics": {
                    "success": success_count,
                    "failed": failed_count,
                    "total": total_count
                },
                "processedAt": update_fields["campaignData.vpsCallback"]["receivedAt"]
            }, status=status.HTTP_200_OK)
        else:
            logger.error(f"❌ VPS Campaign Callback failed to update simulation {simulation_id}")
            return Response({
                "error": "Failed to update simulation with campaign data"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        logger.error(f"❌ VPS Campaign Callback error for simulation {simulation_id}: {str(e)}")
        return Response({
            "error": "Internal server error",
            "details": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
