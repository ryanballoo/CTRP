"""
LLM-SendGrid Integration Test API
================================

Test endpoints for Phase 2 LLM integration wrapper functionality.
"""

import logging
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt

from utils.jwt_auth import CustomJWTAuthentication
from .llm_sendgrid_wrapper import prepare_for_sendgrid, auto_send_approved_campaign, get_user_recipients_for_campaign

logger = logging.getLogger(__name__)


@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def test_prepare_sendgrid(request):
    """
    Test the prepare_for_sendgrid function with sample LLM data
    
    POST /api/simulations/test-prepare-sendgrid/
    
    Request Body:
    {
        "email_data": {
            "simulation_id": "SIM-TEST-123",
            "generatedContent": {
                "subject": "Test Phishing Email",
                "body": "This is a test email body..."
            },
            "metadata": {
                "industry": "finance",
                "department": "Finance",
                "urgency_level": "high"
            }
        },
        "target_recipients": [
            {
                "user_id": "USER-001",
                "email": "test1@example.com",
                "name": "Test User 1"
            }
        ]
    }
    """
    try:
        # Check permissions
        if not hasattr(request.user, 'role') or request.user.role != "SECURITYADMIN":
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)
        
        admin_user_id = getattr(request.user, 'user_id', 'test-admin')
        organization_id = getattr(request.user, 'organizationID', 'test-org')
        
        # Get test data from request
        email_data = request.data.get('email_data', {})
        target_recipients = request.data.get('target_recipients', None)
        
        # Use default test data if none provided
        if not email_data:
            email_data = {
                "simulation_id": "SIM-TEST-WRAPPER",
                "generatedContent": {
                    "subject": "🚨 Urgent: Account Security Update Required",
                    "body": """<html>
<body style="font-family: Arial, sans-serif;">
    <h2 style="color: #d32f2f;">Security Alert</h2>
    <p>Your account requires immediate security verification.</p>
    <p><a href="[SIMULATION-LINK]" style="background: #1976d2; color: white; padding: 10px 20px; text-decoration: none;">Verify Now</a></p>
    <p style="font-size: 12px; color: #666;">This is a cybersecurity training simulation.</p>
</body>
</html>"""
                },
                "metadata": {
                    "industry": "finance",
                    "department": "Finance",
                    "urgency_level": "high",
                    "company_name": "Test Corp"
                },
                "urgency_level": "high"
            }
        
        # Test the prepare_for_sendgrid function
        result = prepare_for_sendgrid(
            email_data=email_data,
            organization_id=organization_id,
            created_by=admin_user_id,
            target_recipients=target_recipients
        )
        
        return Response({
            "success": result["success"],
            "message": "SendGrid preparation test completed",
            "test_data": {
                "input_email_data": email_data,
                "input_recipients": target_recipients,
                "preparation_result": result
            }
        }, status=status.HTTP_200_OK if result["success"] else status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Error testing SendGrid preparation: {e}")
        return Response({
            "success": False,
            "error": f"Test failed: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def test_auto_send_campaign(request):
    """
    Test the auto_send_approved_campaign function
    
    POST /api/simulations/test-auto-send/
    
    Request Body:
    {
        "simulation_id": "SIM-PHISH-1697123456",
        "target_recipients": [...],  // Optional override
        "mock_mode": true  // If true, doesn't actually call email API
    }
    """
    try:
        # Check permissions
        if not hasattr(request.user, 'role') or request.user.role != "SECURITYADMIN":
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)
        
        admin_user_id = getattr(request.user, 'user_id', 'test-admin')
        organization_id = getattr(request.user, 'organizationID', 'test-org')
        
        # Get parameters from request
        simulation_id = request.data.get('simulation_id')
        target_recipients = request.data.get('target_recipients', None)
        mock_mode = request.data.get('mock_mode', True)
        
        if not simulation_id:
            return Response({
                "success": False,
                "error": "simulation_id is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Extract JWT token for email API if not in mock mode
        auth_token = None
        if not mock_mode:
            auth_header = request.headers.get('Authorization', '')
            auth_token = auth_header.replace('Bearer ', '') if auth_header.startswith('Bearer ') else None
        
        # Test the auto_send function
        result = auto_send_approved_campaign(
            simulation_id=simulation_id,
            admin_user_id=admin_user_id,
            organization_id=organization_id,
            target_recipients=target_recipients,
            auth_token=auth_token
        )
        
        return Response({
            "success": result["success"],
            "message": "Auto-send test completed",
            "test_parameters": {
                "simulation_id": simulation_id,
                "admin_user_id": admin_user_id,
                "organization_id": organization_id,
                "mock_mode": mock_mode,
                "has_auth_token": bool(auth_token)
            },
            "send_result": result
        }, status=status.HTTP_200_OK if result["success"] else status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"Error testing auto-send campaign: {e}")
        return Response({
            "success": False,
            "error": f"Test failed: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def test_get_recipients(request):
    """
    Test the get_user_recipients_for_campaign function
    
    GET /api/simulations/test-recipients/?departments=Finance,HR&max_recipients=10
    """
    try:
        # Check permissions
        if not hasattr(request.user, 'role') or request.user.role != "SECURITYADMIN":
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required"
            }, status=status.HTTP_403_FORBIDDEN)
        
        organization_id = getattr(request.user, 'organizationID', 'test-org')
        
        # Get query parameters
        departments_param = request.GET.get('departments', '')
        target_departments = departments_param.split(',') if departments_param else None
        max_recipients = int(request.GET.get('max_recipients', 25))
        
        # Test the get_user_recipients function
        recipients = get_user_recipients_for_campaign(
            organization_id=organization_id,
            target_departments=target_departments,
            max_recipients=max_recipients
        )
        
        return Response({
            "success": True,
            "message": "Recipients retrieval test completed",
            "test_parameters": {
                "organization_id": organization_id,
                "target_departments": target_departments,
                "max_recipients": max_recipients
            },
            "recipients": recipients,
            "recipient_count": len(recipients)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error testing recipient retrieval: {e}")
        return Response({
            "success": False,
            "error": f"Test failed: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
