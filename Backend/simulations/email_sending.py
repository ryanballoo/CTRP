"""
Email Sending API Views
======================

Django REST API endpoint for sending approved phishing email campaigns.
Phase 1: Local backend foundation - validation, logging, mock responses.
Phase 2 will integrate with VPS/SendGrid for actual email delivery.
"""

import json
import logging
from datetime import datetime
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework import serializers
from django.views.decorators.csrf import csrf_exempt

from utils.jwt_auth import CustomJWTAuthentication
from database.models.simulations.simulations import getSimulationByID
from .vps_mailer import send_to_vps_mailer, validate_vps_configuration
from .llm_sendgrid_wrapper import prepare_for_sendgrid
from .email_template_engine import EmailTemplateEngine
from tracking.services import TrackingService

logger = logging.getLogger(__name__)

class EmailCampaignSerializer(serializers.Serializer):
    """
    Validates email campaign data structure for sending
    """
    # Core email content (required)
    subject = serializers.CharField(max_length=500, required=True, help_text="Email subject line")
    body = serializers.CharField(required=True, help_text="HTML/text email content")
    
    # Recipients (required) 
    recipients = serializers.ListField(
        child=serializers.DictField(),
        min_length=1,
        required=True,
        help_text="List of recipient objects with user details"
    )
    
    # Campaign metadata (required)
    simulation_id = serializers.CharField(max_length=100, required=True, help_text="Source simulation ID")
    campaign_name = serializers.CharField(max_length=200, required=True, help_text="Campaign identifier")
    
    # Context fields (optional but recommended)
    industry = serializers.CharField(max_length=100, required=False, default="technology")
    department = serializers.CharField(max_length=100, required=False, default="general") 
    urgency_level = serializers.ChoiceField(
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')],
        required=False,
        default='medium'
    )
    company_name = serializers.CharField(max_length=200, required=False, default="Organization")
    
    # Scheduling (optional)
    schedule_type = serializers.ChoiceField(
        choices=[('immediate', 'Immediate'), ('scheduled', 'Scheduled')],
        required=False,
        default='immediate'
    )
    schedule_datetime = serializers.DateTimeField(required=False, allow_null=True)
    
    # Additional metadata
    description = serializers.CharField(max_length=1000, required=False, default="")
    created_by = serializers.CharField(max_length=100, required=False)
    organization_id = serializers.CharField(max_length=100, required=False)

    def validate_recipients(self, value):
        """Validate recipient list structure"""
        required_fields = ['user_id', 'email']
        for i, recipient in enumerate(value):
            for field in required_fields:
                if field not in recipient:
                    raise serializers.ValidationError(
                        f"Recipient {i+1} missing required field: {field}"
                    )
            # Validate email format
            email = recipient.get('email')
            if not email or '@' not in email:
                raise serializers.ValidationError(
                    f"Recipient {i+1} has invalid email: {email}"
                )
        return value

    def validate_schedule_datetime(self, value):
        """Validate scheduled datetime is in the future"""
        if value and value <= timezone.now():
            raise serializers.ValidationError("Scheduled datetime must be in the future")
        return value


@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def send_email_campaign(request):
    """
    Send approved phishing email campaign to target recipients
    
    POST /api/simulations/send/
    
    Request Body:
    {
        "subject": "Urgent: Account Verification Required",
        "body": "<html>Email content here...</html>",
        "recipients": [
            {
                "user_id": "USER-001",
                "email": "employee1@company.com", 
                "name": "John Doe",
                "department": "Finance",
                "risk_score": 0.75
            }
        ],
        "simulation_id": "SIM-PHISH-1697123456",
        "campaign_name": "Q4 Finance Phishing Campaign",
        "industry": "finance",
        "department": "Finance",
        "urgency_level": "high",
        "company_name": "CyberNest Corp",
        "schedule_type": "immediate",
        "schedule_datetime": null,
        "description": "Quarterly phishing awareness test",
        "created_by": "admin_user_id",
        "organization_id": "ORG-001"
    }
    
    Response:
    {
        "status": "received",
        "success": true,
        "message": "Email campaign queued for delivery",
        "campaign_id": "CAMP-1697123456",
        "data": { ...validated_payload... },
        "delivery_info": {
            "total_recipients": 25,
            "scheduled_for": "2025-11-09T14:30:00Z",
            "estimated_completion": "2025-11-09T15:00:00Z"
        }
    }
    """
    try:
        # Validate user permissions - Only SECURITYADMIN can send campaigns
        if not hasattr(request.user, 'role') or request.user.role != "SECURITYADMIN":
            logger.warning(f"Unauthorized email send attempt by user {getattr(request.user, 'user_id', 'unknown')}")
            return Response({
                "success": False,
                "error": "Access denied - SECURITYADMIN role required for sending email campaigns"
            }, status=status.HTTP_403_FORBIDDEN)

        # Get user context
        admin_user_id = getattr(request.user, 'user_id', 'unknown')
        organization_id = getattr(request.user, 'organizationID', 'unknown')
        
        logger.info(f"📧 Email campaign send request from user {admin_user_id} in org {organization_id}")
        
        # Validate request payload with serializer
        serializer = EmailCampaignSerializer(data=request.data)
        if not serializer.is_valid():
            logger.error(f"❌ Email campaign validation failed: {serializer.errors}")
            return Response({
                "success": False,
                "error": "Validation failed",
                "details": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        validated_data = serializer.validated_data
        
        # Auto-populate user context if not provided
        if not validated_data.get('created_by'):
            validated_data['created_by'] = admin_user_id
        if not validated_data.get('organization_id'):
            validated_data['organization_id'] = organization_id
            
        # Verify simulation exists and is approved (optional validation)
        simulation_id = validated_data['simulation_id']
        simulation = getSimulationByID(simulation_id)
        if simulation:
            generation_data = simulation.get('generationData', {})
            if not generation_data.get('approved', False):
                logger.warning(f"⚠️ Attempt to send unapproved simulation {simulation_id}")
                # Note: In Phase 1, we'll log but not block. Phase 2 can enforce approval.
        
        # Generate campaign ID
        timestamp = int(timezone.now().timestamp())
        campaign_id = f"CAMP-{timestamp}"
        
        # Calculate delivery metadata
        total_recipients = len(validated_data['recipients'])
        schedule_datetime = validated_data.get('schedule_datetime')
        if not schedule_datetime and validated_data.get('schedule_type') == 'immediate':
            schedule_datetime = timezone.now()
        
        # Log campaign details for inspection (Phase 1 - no actual sending)
        campaign_log = {
            "campaign_id": campaign_id,
            "timestamp": timezone.now().isoformat(),
            "admin_user": admin_user_id,
            "organization": organization_id,
            "payload": validated_data,
            "delivery_stats": {
                "total_recipients": total_recipients,
                "scheduled_for": schedule_datetime.isoformat() if schedule_datetime else None,
                "recipient_domains": list(set([r['email'].split('@')[1] for r in validated_data['recipients']])),
                "departments": list(set([r.get('department', 'unknown') for r in validated_data['recipients']]))
            }
        }
        
        # Log to console (Phase 1)
        logger.info(f"📧 EMAIL CAMPAIGN QUEUED:")
        logger.info(f"   Campaign ID: {campaign_id}")
        logger.info(f"   Subject: {validated_data['subject']}")
        logger.info(f"   Recipients: {total_recipients} users")
        logger.info(f"   Organization: {organization_id}")
        logger.info(f"   Simulation: {simulation_id}")
        logger.info(f"   Schedule: {validated_data.get('schedule_type', 'immediate')}")
        
        # Log to file for persistent inspection
        try:
            with open('email_campaigns.log', 'a') as f:
                f.write(json.dumps(campaign_log, indent=2) + "\n" + "="*50 + "\n")
        except Exception as e:
            logger.error(f"Failed to write campaign log to file: {e}")
        
        # Phase 6: Enhanced Professional Email Processing
        logger.info("🚀 Phase 6: Processing email with enhanced template system...")
        
        # Validate VPS configuration first
        vps_config = validate_vps_configuration()
        if not vps_config['valid']:
            logger.error(f"❌ VPS configuration invalid: {vps_config['issues']}")
            return Response({
                "success": False,
                "error": "VPS configuration error",
                "details": vps_config['issues']
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # ENHANCED: Process email through professional template system
        try:
            # Prepare email data for enhanced template processing
            enhanced_email_data = {
                "generatedContent": {
                    "subject": validated_data['subject'],
                    "body": validated_data['body']
                },
                "metadata": {
                    "industry": validated_data.get('industry', 'technology'),
                    "department": validated_data.get('department', 'general'),
                    "urgency_level": validated_data.get('urgency_level', 'medium'),
                    "attack_vector": "credential_harvest",
                    "campaign_name": validated_data['campaign_name']
                },
                "simulation_id": simulation_id,
                # Check for explicit template preferences in request data
                "template_type": validated_data.get('template_type'),
                "sender_profile": validated_data.get('sender_profile')
            }
            
            # Use enhanced template system to generate professional email
            enhanced_result = prepare_for_sendgrid(
                email_data=enhanced_email_data,
                organization_id=organization_id,
                created_by=admin_user_id,
                target_recipients=validated_data['recipients']
            )
            
            if enhanced_result["success"]:
                logger.info(f"✨ Enhanced template processing successful:")
                logger.info(f"   Template: {enhanced_result.get('template_type')} ({enhanced_result.get('template_name', 'N/A')})")
                logger.info(f"   Sender Profile: {enhanced_result.get('sender_profile')}")
                logger.info(f"   Recipients: {enhanced_result['recipient_count']}")
                
                # Use the enhanced payload instead of raw data
                enhanced_payload = enhanced_result["payload"]
                vps_payload = {
                    "subject": enhanced_payload['subject'],
                    "body": enhanced_payload['body'],  # Now contains professional HTML
                    "recipients": enhanced_payload['recipients'],  # Enhanced with template metadata
                    "sender": validated_data.get('sender', {
                        "name": "Security Team",
                        "email": "security@company.com"
                    }),
                    "metadata": enhanced_payload['metadata']  # Enhanced metadata
                }
                
                # Log the enhancement details
                logger.info(f"📧 Email enhanced with professional template system")
                
            else:
                logger.warning(f"⚠️ Enhanced template processing failed: {enhanced_result.get('error')}")
                logger.info("📧 Falling back to basic email formatting...")
                
                # Fallback to original payload structure
                vps_payload = {
                    "subject": validated_data['subject'],
                    "body": validated_data['body'],
                    "recipients": validated_data['recipients'],
                    "sender": validated_data.get('sender', {
                        "name": "Security Team",
                        "email": "security@company.com"
                    }),
                    "metadata": {
                        "simulation_id": simulation_id,
                        "campaign_name": validated_data['campaign_name'],
                        "organization_id": organization_id,
                        "created_by": admin_user_id,
                        "industry": validated_data.get('industry', 'technology'),
                        "department": validated_data.get('department', 'general'),
                        "urgency_level": validated_data.get('urgency_level', 'medium'),
                        "schedule_type": validated_data.get('schedule_type', 'immediate')
                    }
                }
                
        except Exception as template_error:
            logger.error(f"❌ Template processing error: {template_error}")
            logger.info("📧 Falling back to basic email formatting...")
            
            # Fallback to original payload structure
            vps_payload = {
                "subject": validated_data['subject'],
                "body": validated_data['body'],
                "recipients": validated_data['recipients'],
                "sender": validated_data.get('sender', {
                    "name": "Security Team",
                    "email": "security@company.com"
                }),
                "metadata": {
                    "simulation_id": simulation_id,
                    "campaign_name": validated_data['campaign_name'],
                    "organization_id": organization_id,
                    "created_by": admin_user_id,
                    "industry": validated_data.get('industry', 'technology'),
                    "department": validated_data.get('department', 'general'),
                    "urgency_level": validated_data.get('urgency_level', 'medium'),
                    "schedule_type": validated_data.get('schedule_type', 'immediate')
                }
            }
        
        # 🎯 INJECT EMAIL TRACKING BEFORE SENDING TO VPS
        logger.info("🎯 Injecting email tracking pixels and click tracking...")
        
        try:
            # Initialize template engine for tracking injection
            template_engine = EmailTemplateEngine()
            
            # Create tracking records for each recipient and inject tracking
            tracked_recipients = []
            
            for recipient in vps_payload['recipients']:
                try:
                    # Create tracking record for this specific email
                    tracking_record = TrackingService.create_tracking_record(
                        simulation_id=simulation_id,
                        user_data={
                            'email': recipient['email'],
                            'user_id': recipient.get('user_id', ''),
                            'id': recipient.get('user_id', ''),
                            'name': recipient.get('name', '')
                        },
                        email_data={
                            'subject': vps_payload['subject'],
                            'template_type': 'corporate_urgent',
                            'sender_profile': 'corporate_generic'
                        },
                        organization_id=organization_id,
                        employee_id=recipient.get('user_id', '')
                    )
                    
                    if tracking_record:
                        tracking_id = tracking_record.get('tracking_id') or tracking_record.get('_id')
                        logger.info(f"✅ Created tracking record {tracking_id} for {recipient['email']}")
                        
                        # Create recipient with tracking ID for metadata
                        tracked_recipient = recipient.copy()
                        tracked_recipient['tracking_id'] = str(tracking_id)
                        tracked_recipients.append(tracked_recipient)
                        
                    else:
                        logger.error(f"❌ Failed to create tracking record for {recipient['email']}")
                        tracked_recipients.append(recipient)
                        
                except Exception as e:
                    logger.error(f"❌ Tracking record creation failed for {recipient['email']}: {e}")
                    tracked_recipients.append(recipient)
            
            # Inject tracking into email body using first tracking ID
            if tracked_recipients and tracked_recipients[0].get('tracking_id'):
                first_tracking_id = tracked_recipients[0]['tracking_id']
                
                # Inject tracking pixel and click tracking URLs
                from django.conf import settings
                backend_url = getattr(settings, 'BACKEND_URL', 'http://localhost:8000')
                logger.info(f"📍 Using BACKEND_URL for tracking: {backend_url}")
                logger.info(f"📍 Tracking pixel URL will be: {backend_url}/track/open/{first_tracking_id}/")
                
                tracked_body = template_engine.inject_tracking(
                    vps_payload['body'], 
                    first_tracking_id,
                    base_url=backend_url  # Django backend URL for tracking (ngrok or production)
                )
                
                # Verify tracking pixel was injected
                if f'/track/open/{first_tracking_id}/' in tracked_body:
                    logger.info(f"✅ Tracking pixel CONFIRMED in email body")
                else:
                    logger.error(f"❌ Tracking pixel NOT FOUND in email body!")
                
                # Update VPS payload with tracked content
                vps_payload['body'] = tracked_body
                vps_payload['recipients'] = tracked_recipients
                
                logger.info(f"🎯 Tracking injection complete: pixel + click tracking added to email")
                logger.info(f"📧 Tracking IDs: {[r.get('tracking_id', 'None') for r in tracked_recipients]}")
                
            else:
                logger.warning("⚠️ No tracking IDs available - sending without tracking")
                
        except Exception as tracking_error:
            logger.error(f"❌ Tracking injection failed: {tracking_error}")
            logger.info("📧 Continuing with email send without tracking...")
        
        # Send to VPS mailer
        vps_result = send_to_vps_mailer(vps_payload, simulation_id)
        
        if vps_result['success']:
            # VPS send successful
            logger.info(f"✅ VPS email send successful: {vps_result['campaign_id']}")
            
            response_data = {
                "status": "dispatched",
                "success": True,
                "message": f"Email campaign '{validated_data['campaign_name']}' sent successfully via VPS",
                "campaign_id": vps_result['campaign_id'],
                "data": validated_data,
                "delivery_info": {
                    "total_recipients": vps_result.get('recipient_count', total_recipients),
                    "scheduled_for": schedule_datetime.isoformat() if schedule_datetime else None,
                    "recipient_domains": campaign_log["delivery_stats"]["recipient_domains"],
                    "status": vps_result.get('status', 'dispatched'),
                    "vps_response": vps_result.get('api_response', {})
                },
                "vps_details": {
                    "campaign_id": vps_result['campaign_id'],
                    "api_response": vps_result.get('api_response', {}),
                    "timestamp": vps_result.get('vps_response', {}).get('timestamp')
                },
                "next_steps": {
                    "track_delivery": f"/api/simulations/campaigns/{vps_result['campaign_id']}/status/",
                    "view_analytics": f"/api/simulations/campaigns/{vps_result['campaign_id']}/analytics/"
                }
            }
            
            # Add template information if enhanced processing was successful
            try:
                if 'enhanced_result' in locals() and enhanced_result.get("success"):
                    response_data["template_info"] = {
                        "template_type": enhanced_result.get('template_type'),
                        "template_name": enhanced_result.get('template_name'),
                        "sender_profile": enhanced_result.get('sender_profile'),
                        "professional_formatting": True,
                        "detection_confidence": enhanced_result.get('detection_confidence', 'high')
                    }
                    logger.info(f"📧 Enhanced template info added to response: {response_data['template_info']}")
                else:
                    response_data["template_info"] = {
                        "professional_formatting": False,
                        "fallback_used": True,
                        "reason": "Template processing unavailable or failed"
                    }
            except Exception as template_info_error:
                logger.warning(f"⚠️ Could not add template info to response: {template_info_error}")
                response_data["template_info"] = {
                    "professional_formatting": False,
                    "fallback_used": True,
                    "reason": "Template info processing error"
                }
            
            logger.info(f"✅ VPS email campaign {vps_result['campaign_id']} sent successfully")
            
            return Response(response_data, status=status.HTTP_200_OK)
            
        else:
            # VPS send failed
            logger.error(f"❌ VPS email send failed: {vps_result.get('error', 'Unknown error')}")
            
            error_response = {
                "success": False,
                "status": "failed",
                "error": "VPS email send failed",
                "message": vps_result.get('error', 'Unknown VPS error'),
                "campaign_id": None,
                "details": {
                    "vps_error": vps_result.get('details', 'No additional details'),
                    "status_code": vps_result.get('status_code'),
                    "retry_attempts": vps_result.get('retry_attempts', 0),
                    "simulation_id": simulation_id
                },
                "troubleshooting": {
                    "check_vps_status": "Verify VPS mailer service is online",
                    "check_api_key": "Verify VPS_API_KEY is correct in environment",
                    "check_network": "Verify network connectivity to VPS endpoint"
                }
            }
            
            # Return appropriate HTTP status based on VPS response
            if vps_result.get('status_code') in [401, 403]:
                return Response(error_response, status=status.HTTP_401_UNAUTHORIZED)
            elif vps_result.get('status_code') and vps_result['status_code'] >= 500:
                return Response(error_response, status=status.HTTP_502_BAD_GATEWAY)
            else:
                return Response(error_response, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        logger.error(f"💥 Error processing email campaign: {str(e)}")
        return Response({
            "success": False,
            "error": "Internal server error while processing email campaign",
            "details": str(e) if logger.level <= logging.DEBUG else "Contact administrator"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)