from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
import time
from database.models.simulations.simulations import getSimulationByID, createSimulation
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
