"""
Simulation Launch View
=====================

Handles launching approved phishing simulations into active campaigns
"""

import json
import logging
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from utils.jwt_auth import CustomJWTAuthentication
from database.models.simulations.simulations import getSimulationByID, updateSimulation

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def launch_simulation(request, simulation_id):
    """Launch an approved simulation"""
    try:
        # Validate user role
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)

        # Get simulation details
        simulation = getSimulationByID(simulation_id)
        if not simulation:
            return Response({
                'success': False,
                'message': 'Simulation not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check if simulation is approved
        generation_data = simulation.get('generationData', {})
        if not generation_data.get('approved', False):
            return Response({
                'success': False,
                'message': 'Simulation must be approved before launching'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Parse launch parameters from request
        launch_params = request.data if request.data else {}
        
        # Get targeting information
        target_users = launch_params.get('target_users', [])
        target_departments = launch_params.get('target_departments', [])
        
        if not target_users and not target_departments:
            return Response({
                'success': False,
                'message': 'At least one target user or department must be specified'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate targeting data
        organization_id = request.user.organizationID
        if not organization_id:
            return Response({
                'success': False,
                'message': 'Organization context required for targeting'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create campaign data from simulation
        campaign_data = {
            'simulationID': simulation_id,
            'name': f"Campaign for {generation_data.get('generatedContent', {}).get('subject', 'Untitled')}",
            'status': 'active',
            'createdBy': request.user.user_id or request.user.userID,
            'organizationID': organization_id,
            'launchedAt': datetime.utcnow().isoformat(),
            'description': launch_params.get('description', f'Campaign launched from simulation {simulation_id}'),
            'launchType': launch_params.get('launchType', 'immediate'),
            'targetUsers': target_users,
            'targetDepartments': target_departments,
            'settings': {
                'sendTime': launch_params.get('scheduleDateTime', 'immediate'),
                'trackClicks': True,
                'trackOpens': True,
                'trackResponses': True,
                'urgencyLevel': simulation.get('metadata', {}).get('urgency_level', 'medium')
            }
        }
        
        # Create launch metadata
        launch_metadata = {
            'launched': True,
            'launchedAt': datetime.utcnow().isoformat(),
            'launchedBy': request.user.user_id,
            'campaignData': campaign_data
        }
        
        # Update simulation with launch metadata and status
        generation_data['status'] = 'launched'
        update_fields = {
            'status': 'ACTIVE',  # Set simulation status to ACTIVE when launched
            'launchMetadata': launch_metadata,
            'generationData': generation_data,
            'targetUsers': target_users,
            'targetDepartments': target_departments
        }
        updateSimulation(simulation_id, update_fields)
        
        logger.info(f"Simulation {simulation_id} launched successfully by user {request.user.user_id}")
        
        return Response({
            'success': True,
            'message': 'Simulation launched successfully',
            'simulationID': simulation_id,
            'campaignData': campaign_data,
            'launchedAt': launch_metadata['launchedAt']
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error launching simulation {simulation_id}: {str(e)}")
        return Response({
            'success': False,
            'message': f'Failed to launch simulation: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)