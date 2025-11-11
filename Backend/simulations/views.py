from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
import time
from database.models.simulations.simulations import getSimulationByID, createSimulation, deleteSimulation
from database.models.simulation_assignments.simulation_assignments import create_assignment, get_all_assignments
from .tasks import run_simulation_task
from utils.jwt_auth import CustomJWTAuthentication  # <-- new import

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def trigger_simulation(request):
    # Only admins can trigger simulations
    if request.user.role != "ADMIN":
        return Response({"error": "Only admins can trigger simulations"}, status=status.HTTP_403_FORBIDDEN)
    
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
    # Only admins can assign simulations
    if request.user.role != "ADMIN":
        return Response({"error": "Only admins can assign simulations"}, status=status.HTTP_403_FORBIDDEN)
    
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
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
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
