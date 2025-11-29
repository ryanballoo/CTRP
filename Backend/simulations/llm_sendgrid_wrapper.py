"""
Enhanced LLM Integration Wrapper for Professional Phishing Email Generation
==========================================================================

Phase 3: Professional email template system with realistic sender profiles
and industry-specific formatting for effective phishing simulations.

Features:
- Multiple professional email templates (corporate, HR, shipping, social, IT, finance)
- Realistic sender profiles with company branding
- Automatic template detection based on content
- Enhanced HTML formatting for email client compatibility
- Backward compatibility with existing campaigns

This module bridges the gap between:
1. LLM-generated phishing content (from ml/services/phishing_service.py)
2. Professional HTML email templates (email_template_engine.py)
3. SendGrid/VPS-ready email format (for /api/simulations/send/)
"""

import logging
import uuid
import requests
import time
from datetime import datetime, timedelta
from django.utils import timezone
from django.conf import settings
from typing import Dict, List, Optional, Union
from database.models.simulations.simulations import getSimulationByID
from database.models.users import users as user_repo
from .email_template_engine import EmailTemplateEngine

logger = logging.getLogger(__name__)

# Initialize template engine
template_engine = EmailTemplateEngine()



def prepare_for_sendgrid(email_data: Dict, 
                        organization_id: str,
                        created_by: str,
                        target_recipients: Optional[List[Dict]] = None) -> Dict:
    """
    Transform LLM-generated email output into SendGrid/VPS-ready format
    
    Args:
        email_data: Raw LLM generation data containing:
            - subject: Email subject line
            - body: Email body content (HTML or text)
            - urgency_level: Urgency indicator
            - sender_name: Optional sender identity
            - recipients: Optional recipient list
            - metadata: Additional campaign context
            
        organization_id: Organization ID for the campaign
        created_by: Admin user ID creating the campaign
        target_recipients: Override recipient list for campaign
        
    Returns:
        Standardized JSON format ready for /api/simulations/send/ endpoint:
        {
            "subject": "...",
            "body": "...",
            "recipients": [...],
            "simulation_id": "...",
            "campaign_name": "...",
            "metadata": {...}
        }
    """
    try:
        # Extract content from LLM generation data
        generated_content = email_data.get('generatedContent', {})
        if not generated_content:
            # Fallback: try direct access to content fields
            generated_content = {
                'subject': email_data.get('subject', ''),
                'body': email_data.get('body', ''),
            }
        
        # Get simulation metadata
        simulation_id = email_data.get('simulation_id', f"SIM-PREP-{int(timezone.now().timestamp())}")
        metadata = email_data.get('metadata', {})
        
        # Prepare standardized subject
        subject = generated_content.get('subject', 'Security Awareness Training')
        raw_body = generated_content.get('body', '')
        
        # Enhanced template selection and HTML generation
        template_type = email_data.get('template_type') or metadata.get('template_type')
        sender_profile = email_data.get('sender_profile') or metadata.get('sender_profile')
        
        # Auto-detect template type if not specified
        if not template_type:
            template_type = template_engine.detect_template_type({
                'subject': subject,
                'body': raw_body
            })
            logger.info(f"🎯 Auto-detected template type: {template_type}")
        
        # Auto-detect sender profile if not specified
        if not sender_profile:
            sender_profile = template_engine.detect_sender_profile({
                'subject': subject,
                'body': raw_body
            }, template_type)
            logger.info(f"👤 Auto-detected sender profile: {sender_profile}")
        
        # Generate professional HTML using template engine
        try:
            # Prepare sample recipient data for template personalization
            sample_recipient = {
                'name': 'Valued Team Member',
                'department': metadata.get('department', 'General'),
                'email': 'user@company.com'
            }
            
            # Generate professional HTML email
            body = template_engine.generate_professional_html(
                subject=subject,
                body=raw_body,
                template_type=template_type,
                sender_profile=sender_profile,
                recipient_data=sample_recipient
            )
            
            logger.info(f"✨ Generated professional {template_type} template with {sender_profile} profile")
            
        except Exception as e:
            logger.warning(f"⚠️ Template generation failed, using fallback: {e}")
            # Fallback to basic HTML if template generation fails
            if raw_body and not raw_body.strip().startswith('<'):
                body = f"""<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    {raw_body.replace('\n', '<br>')}
</body>
</html>"""
            else:
                body = raw_body or "Professional email content"
        
        # Prepare recipients list
        recipients = target_recipients or email_data.get('recipients', [])
        
        # If no recipients provided, create default structure
        if not recipients:
            recipients = [
                {
                    "user_id": "PLACEHOLDER-USER",
                    "email": "placeholder@domain.com",
                    "name": "Target User",
                    "department": metadata.get('department', 'General'),
                    "risk_score": 0.5
                }
            ]
        
        # Ensure recipients are in correct format with enhanced template metadata
        formatted_recipients = []
        for i, recipient in enumerate(recipients):
            if isinstance(recipient, str):
                # Handle email-only format
                formatted_recipients.append({
                    "user_id": f"USER-{i+1:03d}",
                    "email": recipient,
                    "name": recipient.split('@')[0].replace('.', ' ').title(),
                    "department": metadata.get('department', 'General'),
                    "risk_score": 0.5,
                    "sender_profile": sender_profile,  # NEW: Add sender profile for VPS
                    "template_type": template_type      # NEW: Add template type for VPS
                })
            elif isinstance(recipient, dict):
                # Ensure required fields exist with template enhancements
                formatted_recipients.append({
                    "user_id": recipient.get('user_id', f"USER-{i+1:03d}"),
                    "email": recipient.get('email', f"user{i+1}@domain.com"),
                    "name": recipient.get('name', f"User {i+1}"),
                    "department": recipient.get('department', metadata.get('department', 'General')),
                    "risk_score": recipient.get('risk_score', 0.5),
                    "sender_profile": sender_profile,  # NEW: Add sender profile
                    "template_type": template_type      # NEW: Add template type
                })
        
        # Generate campaign name
        campaign_name = metadata.get('campaign_name') or f"Phishing Campaign: {subject[:30]}..."
        
        # Enhanced metadata object with template information
        sender_config = template_engine.SENDER_PROFILES.get(sender_profile, template_engine.SENDER_PROFILES['corporate_generic'])
        template_name = template_engine.TEMPLATE_TYPES.get(template_type, 'Professional Communication')
        
        campaign_metadata = {
            "industry": metadata.get('industry', sender_config.get('industry', 'general')),
            "department": metadata.get('department', 'General'),
            "urgency_level": email_data.get('urgency_level', metadata.get('urgency_level', 'medium')),
            "sender_name": email_data.get('sender_name', sender_config.get('display_name', 'IT Security Team')),
            "company_name": metadata.get('company_name', sender_config.get('company_name', 'Your Organization')),
            "attack_vector": metadata.get('attack_vector', 'credential_harvest'),
            "difficulty_level": metadata.get('difficulty_level', 'intermediate'),
            "generation_source": "enhanced_llm_wrapper",
            # NEW: Enhanced template metadata
            "template_type": template_type,
            "template_name": template_name,
            "sender_profile": sender_profile,
            "sender_company": sender_config.get('company_name'),
            "sender_domain": sender_config.get('domain_hint'),
            "color_scheme": sender_config.get('color_scheme'),
            "personalization_enabled": True,
            "html_version": "3.0_professional"
        }
        
        # Build enhanced standardized payload for VPS compatibility
        sendgrid_payload = {
            "subject": subject,
            "body": body,
            "recipients": formatted_recipients,
            "simulation_id": simulation_id,
            "campaign_name": campaign_name,
            "industry": campaign_metadata["industry"],
            "department": campaign_metadata["department"],
            "urgency_level": campaign_metadata["urgency_level"],
            "company_name": campaign_metadata["company_name"],
            "schedule_type": "immediate",
            "description": f"Professional {template_name} - {campaign_metadata['attack_vector']}",
            "created_by": created_by,
            "organization_id": organization_id,
            # NEW: Enhanced template information for VPS
            "template_type": template_type,
            "sender_profile": sender_profile,
            "personalized": True,
            "html_enhanced": True,
            "metadata": campaign_metadata
        }
        
        logger.info(f"📧 Enhanced payload prepared: {simulation_id} | Template: {template_type} | Profile: {sender_profile}")
        return {
            "success": True,
            "payload": sendgrid_payload,
            "recipient_count": len(formatted_recipients),
            "template_type": template_type,
            "sender_profile": sender_profile,
            "template_name": template_name,
            "html_enhanced": True,
            "message": f"Professional {template_name} email formatted with {sender_config.get('display_name')} sender profile"
        }
        
    except Exception as e:
        logger.error(f"❌ Error preparing SendGrid payload: {e}")
        return {
            "success": False,
            "error": str(e),
            "payload": None,
            "message": "Failed to prepare email data for SendGrid/VPS pipeline"
        }


def auto_send_approved_campaign(simulation_id: str, 
                              admin_user_id: str,
                              organization_id: str,
                              target_recipients: Optional[List[Dict]] = None,
                              send_endpoint: str = "http://localhost:8000/api/simulations/send/",
                              auth_token: Optional[str] = None) -> Dict:
    """
    Automatically prepare and send an approved phishing campaign
    
    This function bridges the approval workflow with the email sending API.
    Called when an admin approves a campaign or launches it directly.
    
    Args:
        simulation_id: ID of the approved simulation
        admin_user_id: ID of the admin approving/launching
        organization_id: Organization ID for permissions
        target_recipients: List of target recipients (overrides simulation defaults)
        send_endpoint: URL of the email sending API endpoint
        auth_token: JWT token for authentication (if available)
        
    Returns:
        Dict containing send operation result
    """
    try:
        # Get simulation data from database
        simulation = getSimulationByID(simulation_id)
        if not simulation:
            return {
                "success": False,
                "error": "Simulation not found",
                "campaign_id": None
            }
        
        # Verify simulation is approved
        generation_data = simulation.get('generationData', {})
        if not generation_data.get('approved', False):
            return {
                "success": False,
                "error": "Simulation must be approved before sending",
                "campaign_id": None
            }
        
        # Prepare email data for SendGrid
        email_data = {
            "simulation_id": simulation_id,
            "generatedContent": generation_data.get('generatedContent', {}),
            "metadata": simulation.get('metadata', {}),
            "urgency_level": simulation.get('metadata', {}).get('urgency_level', 'medium')
        }
        
        # Transform to SendGrid format
        preparation_result = prepare_for_sendgrid(
            email_data=email_data,
            organization_id=organization_id,
            created_by=admin_user_id,
            target_recipients=target_recipients
        )
        
        if not preparation_result["success"]:
            return {
                "success": False,
                "error": f"Failed to prepare email: {preparation_result['message']}",
                "campaign_id": None
            }
        
        # Send to email API endpoint
        sendgrid_payload = preparation_result["payload"]
        
        # If no auth token provided, skip actual sending (Phase 1 behavior)
        if not auth_token:
            logger.info(f"📝 Email prepared but not sent (no auth token): {simulation_id}")
            return {
                "success": True,
                "message": "Email prepared successfully - ready for manual sending",
                "prepared_payload": sendgrid_payload,
                "campaign_id": f"PREP-{simulation_id}",
                "phase": "preparation_only"
            }
        
        # Phase 6: VPS Integration - use real email sending via VPS endpoint
        # Note: Mock functionality has been replaced with VPS mailer integration
        logger.info(f"🚀 Phase 6: Sending via VPS endpoint instead of {send_endpoint}")
        
        # Import VPS mailer here to avoid circular imports
        from .vps_mailer import send_to_vps_mailer
        
        # Use VPS mailer instead of direct API call
        vps_result = send_to_vps_mailer(sendgrid_payload, simulation_id)
        
        if vps_result['success']:
            logger.info(f"✅ VPS email send successful: {vps_result['campaign_id']}")
            return {
                "success": True,
                "message": "Campaign sent successfully via VPS mailer",
                "campaign_id": vps_result['campaign_id'],
                "recipient_count": vps_result.get('recipient_count', 0),
                "api_response": vps_result.get('api_response', {}),
                "phase": "vps_integration_complete"
            }
        else:
            logger.error(f"❌ VPS email send failed: {vps_result.get('error')}")
            return {
                "success": False,
                "error": f"VPS email send failed: {vps_result.get('error')}",
                "campaign_id": None,
                "details": vps_result.get('details', {}),
                "phase": "vps_integration_failed"
            }
        
        # Legacy code below - kept for reference but not used in Phase 6
        # Make API call to email sending endpoint (old method)
        headers = {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json"
        }
        
        logger.info(f"📤 Sending campaign to {send_endpoint}")
        response = requests.post(send_endpoint, json=sendgrid_payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            campaign_id = result.get('campaign_id', f"SENT-{simulation_id}")
            
            logger.info(f"✅ Campaign sent successfully: {campaign_id}")
            return {
                "success": True,
                "message": "Campaign sent successfully via email API",
                "campaign_id": campaign_id,
                "api_response": result,
                "recipient_count": preparation_result["recipient_count"]
            }
        else:
            error_msg = f"Email API error: {response.status_code} - {response.text}"
            logger.error(f"❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "campaign_id": None,
                "prepared_payload": sendgrid_payload
            }
            
    except requests.exceptions.RequestException as e:
        logger.error(f"❌ Network error sending campaign: {e}")
        return {
            "success": False,
            "error": f"Network error: {str(e)}",
            "campaign_id": None
        }
    except Exception as e:
        logger.error(f"❌ Unexpected error in auto_send_approved_campaign: {e}")
        return {
            "success": False,
            "error": f"Internal error: {str(e)}",
            "campaign_id": None
        }


def get_user_recipients_for_campaign(organization_id: str, 
                                   target_departments: Optional[List[str]] = None,
                                   target_users: Optional[List[str]] = None,
                                   max_recipients: int = 50) -> List[Dict]:
    """
    Fetch actual user recipients from database for campaign targeting
    
    Args:
        organization_id: Organization to pull users from
        target_departments: List of department names to target
        target_users: List of specific user IDs to target
        max_recipients: Maximum number of recipients to return
        
    Returns:
        List of formatted recipient dictionaries
    """
    try:
        recipients = []
        
        if target_users:
            # Get specific users by ID
            for user_id in target_users[:max_recipients]:
                user = user_repo.get_user_by_id(user_id)
                if user and user.get('organizationID') == organization_id:
                    recipients.append({
                        "user_id": user_id,
                        "email": user.get('email', ''),
                        "name": f"{user.get('firstName', '')} {user.get('lastName', '')}".strip(),
                        "department": user.get('department', 'General'),
                        "risk_score": user.get('riskScore', 0.5)
                    })
        
        elif target_departments:
            # Get users by department
            all_users = user_repo.get_users_by_organization(organization_id)
            for user in all_users:
                if len(recipients) >= max_recipients:
                    break
                    
                user_dept = user.get('department', '').lower()
                if any(dept.lower() in user_dept for dept in target_departments):
                    recipients.append({
                        "user_id": str(user.get('_id', user.get('userID', ''))),
                        "email": user.get('email', ''),
                        "name": f"{user.get('firstName', '')} {user.get('lastName', '')}".strip(),
                        "department": user.get('department', 'General'),
                        "risk_score": user.get('riskScore', 0.5)
                    })
        
        else:
            # Get all users from organization (limited)
            all_users = user_repo.get_users_by_organization(organization_id)
            for user in all_users[:max_recipients]:
                recipients.append({
                    "user_id": str(user.get('_id', user.get('userID', ''))),
                    "email": user.get('email', ''),
                    "name": f"{user.get('firstName', '')} {user.get('lastName', '')}".strip(),
                    "department": user.get('department', 'General'),
                    "risk_score": user.get('riskScore', 0.5)
                })
        
        logger.info(f"👥 Retrieved {len(recipients)} recipients for campaign")
        return recipients
        
    except Exception as e:
        logger.error(f"❌ Error retrieving campaign recipients: {e}")
        return []