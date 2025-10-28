"""
Simulation Edit View
==================

Allows SECURITYADMIN users to edit phishing simulation content manually
without re-running the sanitizer.

Date: 2025-10-28
Author: AI Assistant  
Purpose: Implement simulation edit functionality with audit logging
"""

import logging
from datetime import datetime
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from pymongo import ReturnDocument

from utils.jwt_auth import CustomJWTAuthentication
from middleware.role_access.role_access import enforcer
from database.models.simulations.simulations import db

logger = logging.getLogger(__name__)


@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def edit_simulation(request, simulation_id):
    """
    Edit phishing simulation content without re-running sanitizer
    
    Args:
        request: HTTP request with JSON body containing subject, body, and optional note
        simulation_id: Simulation ID to edit
        
    Returns:
        JSON response with edit status
    """
    
    try:
        # 1. Validate Casbin permission
        user_role = getattr(request.user, 'role', None)
        if not enforcer.enforce(user_role, "api/simulations/edit", "access"):
            logger.warning(f"User {request.user.user_id} with role {user_role} denied simulation edit access")
            return JsonResponse({
                "error": "Forbidden: Insufficient permissions to edit simulations"
            }, status=403)
        
        # 2. Parse request data
        data = request.data
        new_subject = data.get('subject')
        new_body = data.get('body')
        note = data.get('note', '')
        
        if not new_subject or not new_body:
            return JsonResponse({
                "error": "Missing required fields: subject and body"
            }, status=400)
        
        # 3. Find simulation by ID
        if db is None:
            logger.error("Database connection not available")
            return JsonResponse({
                "error": "Database connection error"
            }, status=500)
        
        simulations_collection = db['simulations']
        simulation = simulations_collection.find_one({"simulationID": simulation_id})
        
        if not simulation:
            logger.warning(f"Simulation {simulation_id} not found")
            return JsonResponse({
                "error": "Simulation not found"
            }, status=404)
        
        # 4. Update document with edit information
        current_time = datetime.utcnow()
        current_time_str = current_time.isoformat()
        
        # Prepare edit entry
        edit_entry = {
            "editor": request.user.user_id,
            "editedAt": current_time_str,
            "subject": new_subject,
            "body": new_body,
            "note": note
        }
        
        # Update operation
        update_result = simulations_collection.find_one_and_update(
            {"simulationID": simulation_id},
            {
                "$set": {
                    "generatedContent.subject": new_subject,
                    "generatedContent.body": new_body,
                    "metadata.sanitized": False,
                    "approved": False,
                    "updatedAt": current_time_str
                },
                "$push": {
                    "edits": edit_entry
                }
            },
            return_document=ReturnDocument.AFTER
        )
        
        if not update_result:
            logger.error(f"Failed to update simulation {simulation_id}")
            return JsonResponse({
                "error": "Failed to update simulation"
            }, status=500)
        
        # 5. Insert audit log
        audit_collection = db['audit_logs']
        audit_entry = {
            "event": "simulation_edited",
            "simulationID": simulation_id,
            "user": request.user.user_id,
            "timestamp": current_time_str,
            "note": note
        }
        
        try:
            audit_collection.insert_one(audit_entry)
            logger.info(f"Audit log created for simulation edit: {simulation_id}")
        except Exception as audit_error:
            logger.warning(f"Failed to create audit log: {audit_error}")
            # Don't fail the request if audit logging fails
        
        # 6. Log success
        logger.info(f"Simulation {simulation_id} edited by {request.user.user_id}")
        
        # 7. Return success response with version info
        edit_count = len(simulation.get('edits', [])) + 1  # Including the new edit
        return JsonResponse({
            "success": True,
            "simulationID": simulation_id,
            "message": "Simulation updated successfully",
            "data": {
                "simulation_id": simulation_id,
                "updated_fields": ["subject", "body"],
                "edit_version": edit_count,
                "edited_at": current_time_str,
                "editor": request.user.user_id
            }
        }, status=200)
        
    except Exception as e:
        logger.error(f"Error editing simulation {simulation_id}: {str(e)}")
        return JsonResponse({
            "error": f"Internal server error: {str(e)}"
        }, status=500)


@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_edit_history(request, simulation_id):
    """
    Get edit history for a simulation
    
    Args:
        request: HTTP request
        simulation_id: Simulation ID to get history for
        
    Returns:
        JSON response with edit history
    """
    
    try:
        # 1. Validate Casbin permission
        user_role = getattr(request.user, 'role', None)
        if not enforcer.enforce(user_role, "api/simulations/edit", "access"):
            logger.warning(f"User {request.user.user_id} with role {user_role} denied simulation edit history access")
            return JsonResponse({
                "error": "Forbidden: Insufficient permissions to view edit history"
            }, status=403)
        
        # 2. Find simulation by ID
        if db is None:
            logger.error("Database connection not available")
            return JsonResponse({
                "error": "Database connection error"
            }, status=500)
        
        simulations_collection = db['simulations']
        simulation = simulations_collection.find_one({"simulationID": simulation_id})
        
        if not simulation:
            logger.warning(f"Simulation {simulation_id} not found")
            return JsonResponse({
                "error": "Simulation not found"
            }, status=404)
        
        # 3. Get edit history
        edits = simulation.get('edits', [])
        original_content = simulation.get('generationData', {}).get('generatedContent', {})
        
        # 4. Format history response
        history = []
        
        # Add original version
        history.append({
            "version": 0,
            "type": "original",
            "subject": original_content.get('subject', ''),
            "body": original_content.get('body', ''),
            "created_at": simulation.get('createdAt'),
            "created_by": simulation.get('createdBy'),
            "note": "Original AI-generated content"
        })
        
        # Add edit versions (sorted by date)
        sorted_edits = sorted(edits, key=lambda x: x.get('editedAt', ''))
        for i, edit in enumerate(sorted_edits):
            history.append({
                "version": i + 1,
                "type": "edit",
                "subject": edit.get('subject', ''),
                "body": edit.get('body', ''),
                "created_at": edit.get('editedAt'),
                "created_by": edit.get('editor'),
                "note": edit.get('note', '')
            })
        
        return JsonResponse({
            "success": True,
            "simulation_id": simulation_id,
            "current_version": len(history) - 1,
            "total_versions": len(history),
            "history": history
        }, status=200)
        
    except Exception as e:
        logger.error(f"Error getting edit history for simulation {simulation_id}: {str(e)}")
        return JsonResponse({
            "error": f"Internal server error: {str(e)}"
        }, status=500)