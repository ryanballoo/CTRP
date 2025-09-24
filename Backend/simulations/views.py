from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
from database.models.simulations.simulations import getSimulationByID, createSimulation
from database.models.simulation_assignments.simulation_assignments import create_assignment, get_all_assignments
from .tasks import run_simulation_task
from utils.drf_jwt_auth import JWTAuthentication

@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def trigger_simulation(request):
    """
    Trigger a new simulation and schedule it via Celery.
    Expected JSON: { "simulationID": "SIM-001", "type": "Phishing", "targetUsers": ["user1","user2"] }
    """
    data = request.data
    simID = data.get("simulationID")
    simType = data.get("type")
    targetUsers = data.get("targetUsers", [])

    # Ensure simulation exists
    sim = getSimulationByID(simID)
    if not sim:
        createSimulation(simID, simType)

    # Create assignment for target users
    assignment_id = create_assignment(
        simulationID=simID,
        targetUsers=targetUsers,
        createdBy=request.user.user_id,
        launchTime=datetime.utcnow()
    )

    # Trigger background Celery task
    run_simulation_task.delay(simID, targetUsers)

    return Response({"message": "Simulation triggered", "assignment_id": assignment_id}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def assign_simulation(request):
    """
    Manually assign a simulation to users.
    """
    data = request.data
    simID = data.get("simulationID")
    targetUsers = data.get("targetUsers", [])
    launchTime = datetime.utcnow()

    assignment_id = create_assignment(
        simulationID=simID,
        targetUsers=targetUsers,
        createdBy=request.user.user_id,
        launchTime=launchTime
    )

    return Response({"message": "Simulation assigned", "assignment_id": assignment_id}, status=status.HTTP_201_CREATED)

@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def track_simulation(request):
    """
    Track all simulation assignments (or optionally filter by simulationID)
    """
    simID = request.query_params.get("simulationID")

    if simID:
        from database.models.simulation_assignments.simulation_assignments import get_assignments_by_simulation
        assignments = get_assignments_by_simulation(simID)
    else:
        assignments = get_all_assignments()

    return Response({"assignments": assignments}, status=status.HTTP_200_OK)

