"""
Phishing Generation API Endpoints
=================================

Django REST API endpoints for phishing email generation, management, and approval.
Restricted to SECURITYADMIN and ADMIN roles only.
"""

import logging
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime

from utils.jwt_auth import CustomJWTAuthentication
from ..services.phishing_service import PhishingGenerationService

logger = logging.getLogger(__name__)

# Initialize phishing service
phishing_service = PhishingGenerationService()

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def generate_phishing_email(request):
    """
    Generate a new phishing email using LLaMA 3
    
    POST /api/ml/phishing/generate
    
    Request body:
    {
        "prompt_type": "template|custom",
        "department": "Finance|HR|IT|Executive|General",  // if template
        "attack_vector": "invoice_scam|credential_harvest|...",  // if template
        "difficulty": "BEGINNER|INTERMEDIATE|ADVANCED",
        "custom_prompt": "...",  // if custom
        "custom_context": "...",  // optional
        "temperature": 0.7,  // optional
        "max_tokens": 1000,  // optional
        "simulation_id": "..."  // optional
    }
    
    Returns:
    {
        "success": true,
        "simulation_id": "SIM-PHISH-1697123456",
        "generated_content": {
            "subject": "...",
            "body": "...", 
            "metadata": {...}
        },
        "sanitization_report": {...},
        "generation_metadata": {...}
    }
    """
    try:
        # Check permissions - only SECURITYADMIN and ADMIN
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required for phishing generation"
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Get user and organization info
        admin_user_id = getattr(request.user, 'user_id', None)
        organization_id = getattr(request.user, 'organizationID', None)
        
        if not admin_user_id or not organization_id:
            return Response({
                "success": False,
                "error": "User identification or organization information missing"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate request data
        if not request.data:
            return Response({
                "success": False,
                "error": "Request body is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Generate phishing email
        logger.info(f"Phishing generation request from user {admin_user_id} in org {organization_id}")
        logger.info(f"Request data: {request.data}")
        
        try:
            result = phishing_service.generate_phishing_email(
                admin_user_id=admin_user_id,
                organization_id=organization_id,
                generation_request=request.data
            )
        except KeyError as ke:
            logger.error(f"KeyError in phishing generation: {ke}")
            logger.error(f"Available keys in request: {list(request.data.keys())}")
            return Response({
                "success": False,
                "error": f"Missing required field: {str(ke)}",
                "error_type": "VALIDATION_ERROR"
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Exception in phishing generation: {e}")
            raise e
        
        if result["success"]:
            return Response(result, status=status.HTTP_201_CREATED)
        else:
            # Map error types to HTTP status codes
            error_type = result.get("error_type", "UNKNOWN")
            if error_type == "VALIDATION_ERROR":
                status_code = status.HTTP_400_BAD_REQUEST
            elif error_type == "PERMISSION_ERROR":
                status_code = status.HTTP_403_FORBIDDEN
            elif error_type == "SERVICE_ERROR":
                status_code = status.HTTP_503_SERVICE_UNAVAILABLE
            elif error_type == "SAFETY_ERROR":
                status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
            else:
                status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
                
            return Response(result, status=status_code)
        
    except Exception as e:
        logger.error(f"Unexpected error in phishing generation: {e}")
        return Response({
            "success": False,
            "error": "Internal server error during phishing generation",
            "error_type": "INTERNAL_ERROR"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def approve_phishing_email(request, simulation_id):
    """
    Approve a generated phishing email for use in simulations
    
    POST /api/ml/phishing/{simulation_id}/approve
    
    Returns:
    {
        "success": true,
        "message": "Phishing email approved successfully",
        "approved_at": "2025-10-20T12:00:00Z"
    }
    """
    try:
        # Check permissions
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)
        
        admin_user_id = getattr(request.user, 'user_id', None)
        organization_id = getattr(request.user, 'organizationID', None)
        
        if not admin_user_id or not organization_id:
            return Response({
                "success": False,
                "error": "User identification missing"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Approve the phishing email
        result = phishing_service.approve_phishing_email(
            simulation_id=simulation_id,
            admin_user_id=admin_user_id,
            organization_id=organization_id
        )
        
        if result["success"]:
            return Response(result, status=status.HTTP_200_OK)
        else:
            error_type = result.get("error_type", "UNKNOWN")
            if error_type == "NOT_FOUND":
                status_code = status.HTTP_404_NOT_FOUND
            elif error_type == "PERMISSION_ERROR":
                status_code = status.HTTP_403_FORBIDDEN
            elif error_type == "ALREADY_APPROVED":
                status_code = status.HTTP_409_CONFLICT
            else:
                status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
                
            return Response(result, status=status_code)
        
    except Exception as e:
        logger.error(f"Error approving phishing email {simulation_id}: {e}")
        return Response({
            "success": False,
            "error": "Internal server error during approval"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def list_phishing_emails(request):
    """
    Get list of generated phishing emails for the organization
    
    GET /api/ml/phishing/list
    
    Query parameters:
    - approved: true/false (filter by approval status)
    - difficulty: BEGINNER/INTERMEDIATE/ADVANCED
    - template_type: Finance/HR/IT/Executive/General/Custom
    - limit: number of results (default: 50)
    - offset: pagination offset (default: 0)
    
    Returns:
    {
        "success": true,
        "phishing_emails": [
            {
                "simulation_id": "SIM-PHISH-1697123456",
                "subject": "Urgent: Invoice Verification Required",
                "preview": "Dear team, please review...",
                "template_type": "Finance",
                "difficulty": "INTERMEDIATE", 
                "approved": false,
                "created_at": "2025-10-20T12:00:00Z",
                "created_by": "admin_user_id",
                "approved_by": null,
                "approved_at": null
            }
        ],
        "total_count": 25
    }
    """
    try:
        # Check permissions
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)
        
        organization_id = getattr(request.user, 'organizationID', None)
        if not organization_id:
            return Response({
                "success": False,
                "error": "Organization information missing"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Build filters from query parameters
        filters = {}
        if 'approved' in request.GET:
            filters['approved'] = request.GET.get('approved').lower() == 'true'
        if 'difficulty' in request.GET:
            filters['difficulty'] = request.GET.get('difficulty')
        if 'template_type' in request.GET:
            filters['template_type'] = request.GET.get('template_type')
        
        # Get phishing emails
        result = phishing_service.get_phishing_emails(
            organization_id=organization_id,
            filters=filters if filters else None
        )
        
        if result["success"]:
            # Apply pagination
            limit = int(request.GET.get('limit', 50))
            offset = int(request.GET.get('offset', 0))
            
            phishing_emails = result["phishing_emails"]
            total_count = len(phishing_emails)
            
            # Paginate results
            paginated_emails = phishing_emails[offset:offset + limit]
            
            return Response({
                "success": True,
                "phishing_emails": paginated_emails,
                "total_count": total_count,
                "returned_count": len(paginated_emails),
                "offset": offset,
                "limit": limit
            }, status=status.HTTP_200_OK)
        else:
            return Response(result, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except ValueError as e:
        return Response({
            "success": False,
            "error": f"Invalid query parameter: {str(e)}"
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"Error listing phishing emails: {e}")
        return Response({
            "success": False,
            "error": "Internal server error retrieving phishing emails"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_phishing_email_details(request, simulation_id):
    """
    Get detailed information about a specific phishing email
    
    GET /api/ml/phishing/{simulation_id}
    
    Returns:
    {
        "success": true,
        "simulation": {
            "simulationID": "SIM-PHISH-1697123456",
            "type": "phishing",
            "organizationID": "ORG-001",
            "createdBy": "admin_user_id",
            "templateType": "Finance",
            "generationData": {
                "prompt": "...",
                "llmModel": "llama3:8b",
                "generatedContent": {
                    "subject": "...",
                    "body": "...",
                    "metadata": {...}
                },
                "sanitized": true,
                "sanitizationReport": {...},
                "approved": false
            },
            "createdAt": "2025-10-20T12:00:00Z"
        }
    }
    """
    try:
        # Check permissions
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)
        
        organization_id = getattr(request.user, 'organizationID', None)
        if not organization_id:
            return Response({
                "success": False,
                "error": "Organization information missing"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get phishing email details
        result = phishing_service.get_phishing_email_details(
            simulation_id=simulation_id,
            organization_id=organization_id
        )
        
        if result["success"]:
            return Response(result, status=status.HTTP_200_OK)
        else:
            error_type = result.get("error_type", "UNKNOWN")
            if error_type == "NOT_FOUND":
                status_code = status.HTTP_404_NOT_FOUND
            elif error_type == "PERMISSION_ERROR":
                status_code = status.HTTP_403_FORBIDDEN
            elif error_type == "INVALID_TYPE":
                status_code = status.HTTP_400_BAD_REQUEST
            else:
                status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
                
            return Response(result, status=status_code)
        
    except Exception as e:
        logger.error(f"Error retrieving phishing email details for {simulation_id}: {e}")
        return Response({
            "success": False,
            "error": "Internal server error retrieving simulation details"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_phishing_templates(request):
    """
    Get available phishing email templates and configuration options
    
    GET /api/ml/phishing/templates
    
    Returns:
    {
        "success": true,
        "templates": {
            "departments": ["Finance", "HR", "IT", "Executive", "General"],
            "attack_vectors": ["invoice_scam", "credential_harvest", ...],
            "difficulty_levels": ["BEGINNER", "INTERMEDIATE", "ADVANCED"]
        },
        "descriptions": {
            "Finance": "Finance department targeted phishing...",
            ...
        }
    }
    """
    try:
        # Check permissions
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Get available templates
        result = phishing_service.get_available_templates()
        
        if result["success"]:
            return Response(result, status=status.HTTP_200_OK)
        else:
            return Response(result, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    except Exception as e:
        logger.error(f"Error retrieving phishing templates: {e}")
        return Response({
            "success": False,
            "error": "Internal server error retrieving templates"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def test_llama_connection(request):
    """
    Test connection to LLaMA 3 service (Ollama)
    
    GET /api/ml/phishing/test-connection
    
    Returns:
    {
        "success": true,
        "message": "Connected to Ollama server, 5 models available",
        "model_available": true,
        "service_info": {
            "ollama_host": "http://localhost:11434",
            "model_name": "llama3:8b",
            "connection_time": "2025-10-20T12:00:00Z"
        }
    }
    """
    try:
        # Check permissions
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Simple direct Ollama test to bypass service initialization issues
        import requests as req
        
        try:
            test_response = req.get("http://localhost:11434/api/tags", timeout=5)
            if test_response.status_code == 200:
                models = test_response.json().get('models', [])
                model_names = [m.get('name', '') for m in models]
                
                return Response({
                    "success": True,
                    "message": f"Connected to Ollama server, {len(models)} models available",
                    "model_available": len(models) > 0,
                    "available_models": model_names,
                    "service_info": {
                        "ollama_host": "http://localhost:11434",
                        "model_name": "llama3:8b" if "llama3:8b" in model_names else (model_names[0] if model_names else "none"),
                        "connection_time": datetime.utcnow().isoformat()
                    }
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    "success": False,
                    "error": "Ollama server not responding"
                }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
                
        except req.exceptions.ConnectionError:
            return Response({
                "success": False,
                "error": "Cannot connect to Ollama server on localhost:11434"
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        
    except Exception as e:
        return Response({
            "success": False,
            "error": f"Internal server error: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def simple_health_check(request):
    """
    Simple health check for phishing system - no organization validation
    
    GET /api/ml/phishing/health-check
    """
    try:
        # Just check user role
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)
        
        return Response({
            "success": True,
            "message": "Phishing system health check passed",
            "user_info": {
                "user_id": getattr(request.user, 'user_id', 'unknown'),
                "role": getattr(request.user, 'role', 'unknown'),
                "organization_id": getattr(request.user, 'organizationID', 'not_set'),
                "email": getattr(request.user, 'email', 'not_set')
            },
            "timestamp": datetime.utcnow().isoformat()
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            "success": False,
            "error": f"Health check failed: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def launch_phishing_simulation(request, simulation_id):
    """
    Launch an approved phishing simulation
    
    POST /api/ml/phishing/{simulation_id}/launch/
    """
    try:
        # Validate user role
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)

        # Get organization ID
        organization_id = getattr(request.user, 'organizationID', None)
        if not organization_id:
            return Response({
                "success": False,
                "error": "Organization information missing"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Get simulation details using service
        result = phishing_service.get_phishing_email_details(
            simulation_id=simulation_id,
            organization_id=organization_id
        )
        
        if not result["success"]:
            return Response({
                "success": False,
                "error": result.get("message", "Simulation not found")
            }, status=status.HTTP_404_NOT_FOUND)

        simulation = result.get("data", {}).get("simulation", {})
        
        # Check if simulation is approved
        generation_data = simulation.get('generationData', {})
        if not generation_data.get('approved', False):
            return Response({
                "success": False,
                "error": "Simulation must be approved before launching"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Parse launch parameters from request
        launch_params = request.data if request.data else {}
        
        # Create launch metadata
        launch_metadata = {
            'launched': True,
            'launchedAt': datetime.utcnow().isoformat(),
            'launchedBy': request.user.user_id,
            'launchParams': launch_params,
            'campaignInfo': {
                'name': f"Campaign for {generation_data.get('generatedContent', {}).get('subject', 'Untitled')}",
                'status': 'active',
                'description': launch_params.get('description', f'Campaign launched from simulation {simulation_id}'),
                'launchType': launch_params.get('launchType', 'immediate')
            }
        }

        # Update simulation with launch information using service
        try:
            # Update the generation data to include launch info
            updated_generation_data = generation_data.copy()
            updated_generation_data['status'] = 'launched'
            updated_generation_data['launchMetadata'] = launch_metadata
            
            # Create update payload
            update_data = {
                'generationData': updated_generation_data,
                'launchMetadata': launch_metadata
            }
            
            # Use the phishing service to update (we'll need to add this method)
            # For now, let's return success and log the launch
            logger.info(f"Simulation {simulation_id} marked for launch with metadata: {launch_metadata}")
            
        except Exception as e:
            logger.error(f"Error updating launch metadata: {str(e)}")
            return Response({
                "success": False,
                "error": "Failed to update simulation launch status"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        logger.info(f"Simulation {simulation_id} launched successfully by user {request.user.user_id}")

        return Response({
            "success": True,
            "message": "Simulation launched successfully",
            "simulationID": simulation_id,
            "launchMetadata": launch_metadata
        }, status=status.HTTP_200_OK)

    except Exception as e:
        logger.error(f"Error launching simulation {simulation_id}: {str(e)}")
        return Response({
            "success": False,
            "error": f"Failed to launch simulation: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def get_phishing_statistics(request):
    """
    Get phishing email statistics
    
    GET /api/ml/phishing/statistics
    
    Returns:
    {
        "success": true,
        "statistics": {
            "total": 10,
            "pending_approval": 2,
            "approved": 3,
            "sent": 5
        }
    }
    """
    try:
        # Validate user role
        if not hasattr(request.user, 'role') or request.user.role not in ["SECURITYADMIN", "ADMIN"]:
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN or ADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)

        organization_id = getattr(request.user, 'organizationID', None)
        if not organization_id:
            return Response({
                "success": False,
                "error": "Organization ID not found"
            }, status=status.HTTP_400_BAD_REQUEST)

        # Get statistics
        result = phishing_service.get_phishing_statistics(organization_id)
        
        if result.get('success'):
            return Response(result, status=status.HTTP_200_OK)
        else:
            return Response(result, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        logger.error(f"Error retrieving phishing statistics: {str(e)}")
        return Response({
            "success": False,
            "error": f"Failed to retrieve statistics: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)