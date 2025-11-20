"""
VPS Email Service Integration
============================

Phase 6: Real email sending via VPS endpoint integration with comprehensive analytics
Replaces mock functionality with actual HTTP POST to VPS mailer service.
Includes full request tracking, campaign analytics, and enhanced error handling.
"""

import requests
import logging
import time
import uuid
from datetime import datetime
from django.conf import settings
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


def send_to_vps_mailer(payload: Dict, simulation_id: str) -> Dict:
    """
    Send email campaign to VPS mailer endpoint with comprehensive tracking
    
    Args:
        payload: The prepared email payload with campaign data
        simulation_id: The simulation ID for tracking
        
    Returns:
        Response from VPS mailer service with enhanced analytics data
    """
    # Generate unique request ID for complete traceability
    request_id = f"CTR-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8]}"
    
    # Get VPS configuration
    vps_url = settings.VPS_MAILER_URL
    api_key = settings.VPS_API_KEY
    timeout = getattr(settings, 'VPS_TIMEOUT', 30)
    max_retries = getattr(settings, 'VPS_RETRY_ATTEMPTS', 3)
    
    # Validate configuration
    if not api_key:
        logger.error(f"❌ VPS_API_KEY not configured - Request ID: {request_id}")
        return {
            "success": False,
            "error": "VPS API key not configured",
            "campaign_id": None,
            "request_id": request_id
        }
    
    if not vps_url:
        logger.error(f"❌ VPS_MAILER_URL not configured - Request ID: {request_id}")
        return {
            "success": False,
            "error": "VPS mailer URL not configured",
            "campaign_id": None,
            "request_id": request_id
        }

    # Extract campaign information for headers
    recipients = payload.get("recipients", [])
    campaign_name = payload.get("campaign_name", f"Campaign-{simulation_id}")
    department = payload.get("department", "")
    risk_level = payload.get("risk_level", "medium")
    
    # Comprehensive HTTP headers for VPS communication and analytics
    headers = {
        # 🔐 REQUIRED AUTHENTICATION HEADERS
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        
        # 🏷️ SYSTEM IDENTIFICATION HEADERS
        "X-Origin-System": "CTRP-Backend",
        "X-Request-ID": request_id,
        "X-Django-Version": "4.2",
        "User-Agent": "CyberNest-PhishingSimulator/1.0",
        
        # 📊 CAMPAIGN TRACKING HEADERS
        "X-Campaign-Name": campaign_name,
        "X-Simulation-ID": simulation_id,
        "X-Department": department,
        "X-Risk-Level": risk_level,
        "X-Recipient-Count": str(len(recipients)),
        
        # 🕐 TIMING AND METADATA HEADERS
        "X-Timestamp": datetime.now().isoformat(),
        "X-Timezone": "UTC",
        "X-Client-IP": "localhost",  # Could be enhanced with actual client IP
        "X-Session-Type": "phishing-simulation"
    }
    
    # Prepare enhanced VPS payload with analytics and tracking data
    vps_payload = {
        # Core email content (Django format that VPS expects)
        "subject": payload.get("subject", "Security Training"),
        "body": payload.get("body", ""),  # VPS expects 'body' not 'html_content'
        "recipients": recipients,
        "simulation_id": simulation_id,
        "campaign_name": campaign_name,
        
        # Enhanced sender information
        "sender": {
            "name": payload.get("sender", {}).get("name", "CyberNest Security Team"),
            "email": payload.get("sender", {}).get("email", "security@cybernest-security.online")
        },
        
        # Campaign analytics and context
        "campaign_metadata": {
            "simulation_id": simulation_id,
            "request_id": request_id,
            "timestamp": datetime.now().isoformat(),
            "source": "cybernest-phishing-simulator",
            "email_type": "phishing_simulation",
            "recipient_count": len(recipients),
            "department": department,
            "risk_level": risk_level,
            "created_by": payload.get("created_by", "system"),
            "organization_id": payload.get("organization_id", ""),
            "campaign_type": payload.get("campaign_type", "standard")
        },
        
        # Processing instructions for VPS
        "processing_options": {
            "sendgrid_format": True,
            "use_personalization": False,  # Use simple format to avoid personalization errors
            "add_tracking_pixels": False,  # We already injected tracking in Django - don't override
            "enable_analytics": True,
            "priority": payload.get("priority", "normal")
        }
    }
    
    # Enhanced campaign logging with comprehensive details
    logger.info("🚀 SENDING EMAIL CAMPAIGN TO VPS MAILER")
    logger.info("=" * 80)
    logger.info(f"🎯 VPS Endpoint: {vps_url}")
    logger.info(f"📧 Campaign ID: {simulation_id}")
    logger.info(f"🆔 Request ID: {request_id}")
    logger.info(f"📝 Campaign Name: {campaign_name}")
    logger.info(f"📧 Subject: {payload.get('subject', 'N/A')}")
    logger.info(f"👥 Recipients: {len(recipients)}")
    logger.info(f"🏢 Department: {department or 'Not specified'}")
    logger.info(f"⚠️ Risk Level: {risk_level}")
    logger.info(f"🔑 API Key: {'*' * (len(api_key) - 4) + api_key[-4:] if len(api_key) > 4 else '***'}")
    logger.info(f"⏱️ Timeout: {timeout}s")
    logger.info(f"🔄 Max Retries: {max_retries}")
    logger.info(f"📊 Analytics: Enabled")
    
    # Track campaign start time for performance analytics
    campaign_start_time = datetime.now()
    
    # Attempt to send with enhanced retry logic and error tracking
    last_error = None
    retry_delays = []
    
    for attempt in range(max_retries):
        try:
            if attempt > 0:
                logger.info(f"🔄 Retry attempt {attempt + 1}/{max_retries}")
                time.sleep(min(2 ** attempt, 10))  # Exponential backoff, max 10s
            
            logger.info(f"📤 Sending POST request to VPS mailer...")
            
            response = requests.post(
                vps_url,
                json=vps_payload,
                headers=headers,
                timeout=timeout,
                verify=True  # Verify SSL certificates
            )
            
            logger.info(f"📥 VPS Response Status: {response.status_code}")
            
            # Parse response
            try:
                response_data = response.json()
            except ValueError:
                response_data = {"raw_response": response.text}
            
            if response.status_code == 200:
                # Success response
                campaign_id = response_data.get('campaign_id', f"VPS-{simulation_id}-{int(datetime.now().timestamp())}")
                
                # Calculate campaign timing
                campaign_duration = (datetime.now() - campaign_start_time).total_seconds()
                
                logger.info("✅ VPS EMAIL SEND SUCCESSFUL!")
                logger.info(f"📨 Campaign ID: {campaign_id}")
                logger.info(f"🆔 Request ID: {request_id}")
                logger.info(f"📊 Status: {response_data.get('status', 'sent')}")
                logger.info(f"📈 Recipients Processed: {response_data.get('sent', len(recipients))}")
                logger.info(f"⏱️ Campaign Duration: {campaign_duration:.2f}s")
                logger.info("=" * 80)
                
                return {
                    "success": True,
                    "message": "Campaign sent successfully via VPS mailer",
                    "campaign_id": campaign_id,
                    "request_id": request_id,
                    "api_response": response_data,
                    "recipient_count": len(recipients),
                    "sent_count": response_data.get('sent', 0),
                    "failed_count": response_data.get('failed', 0),
                    "status": "dispatched",
                    "processing_time_seconds": campaign_duration,
                    "retry_attempts": attempt,
                    "vps_response": {
                        "status_code": response.status_code,
                        "headers": dict(response.headers),
                        "timestamp": datetime.now().isoformat(),
                        "data": response_data
                    },
                    "analytics": {
                        "campaign_start": campaign_start_time.isoformat(),
                        "campaign_name": campaign_name,
                        "department": department,
                        "risk_level": risk_level
                    }
                }
                
            elif response.status_code in [401, 403]:
                # Authentication/authorization error
                logger.error(f"🔐 VPS Authentication failed: {response.status_code}")
                logger.error(f"Response: {response.text}")
                
                return {
                    "success": False,
                    "error": f"VPS authentication failed (HTTP {response.status_code})",
                    "campaign_id": None,
                    "details": response_data,
                    "status_code": response.status_code
                }
                
            elif response.status_code >= 500:
                # Server error - should retry
                last_error = f"VPS server error (HTTP {response.status_code}): {response.text}"
                logger.warning(f"⚠️ {last_error}")
                
                if attempt == max_retries - 1:  # Last attempt
                    logger.error(f"❌ VPS server error - all retries exhausted")
                    return {
                        "success": False,
                        "error": "VPS server error after all retries",
                        "campaign_id": None,
                        "details": response_data,
                        "status_code": response.status_code,
                        "retry_attempts": max_retries
                    }
                continue  # Retry
                
            else:
                # Client error (4xx) - don't retry
                logger.error(f"❌ VPS client error: HTTP {response.status_code}")
                logger.error(f"Response: {response.text}")
                
                return {
                    "success": False,
                    "error": f"VPS request error (HTTP {response.status_code})",
                    "campaign_id": None,
                    "details": response_data,
                    "status_code": response.status_code
                }
                
        except requests.exceptions.ConnectTimeout:
            last_error = f"Connection timeout to VPS endpoint (>{timeout}s)"
            logger.warning(f"⏱️ {last_error}")
            
        except requests.exceptions.ConnectionError as e:
            last_error = f"Connection error to VPS endpoint: {str(e)}"
            logger.warning(f"🔌 {last_error}")
            
        except requests.exceptions.RequestException as e:
            last_error = f"Request error: {str(e)}"
            logger.warning(f"📡 {last_error}")
            
        except Exception as e:
            last_error = f"Unexpected error: {str(e)}"
            logger.error(f"💥 {last_error}")
            
        if attempt == max_retries - 1:  # Last attempt
            logger.error(f"❌ VPS connection failed - all retries exhausted")
            logger.error(f"Final error: {last_error}")
            
            return {
                "success": False,
                "error": "VPS connection failed after all retries",
                "campaign_id": None,
                "details": last_error,
                "retry_attempts": max_retries
            }


def validate_vps_configuration() -> Dict:
    """
    Comprehensive VPS configuration validation with enhanced checks
    
    Returns:
        Dictionary with detailed validation results and configuration status
    """
    issues = []
    warnings = []
    
    # Check required settings
    vps_url = getattr(settings, 'VPS_MAILER_URL', '')
    api_key = getattr(settings, 'VPS_API_KEY', '')
    
    if not vps_url:
        issues.append("VPS_MAILER_URL not configured")
    elif not vps_url.startswith(('https://', 'http://')):
        issues.append("VPS_MAILER_URL must start with http:// or https://")
    elif vps_url.startswith('http://'):
        warnings.append("VPS_MAILER_URL uses HTTP instead of HTTPS (security risk for production)")
        
    if not api_key:
        issues.append("VPS_API_KEY not configured")
    elif len(api_key) < 20:
        warnings.append("VPS_API_KEY seems too short (should be a secure token)")
        
    # Check optional settings with enhanced validation
    timeout = getattr(settings, 'VPS_TIMEOUT', 30)
    if timeout < 5:
        issues.append(f"VPS_TIMEOUT ({timeout}s) too low (minimum 5 seconds)")
    elif timeout > 120:
        issues.append(f"VPS_TIMEOUT ({timeout}s) too high (maximum 120 seconds)")
    elif timeout < 15:
        warnings.append(f"VPS_TIMEOUT ({timeout}s) is quite low for email processing")
        
    retry_attempts = getattr(settings, 'VPS_RETRY_ATTEMPTS', 3)
    if retry_attempts < 1:
        issues.append(f"VPS_RETRY_ATTEMPTS ({retry_attempts}) must be at least 1")
    elif retry_attempts > 10:
        issues.append(f"VPS_RETRY_ATTEMPTS ({retry_attempts}) too high (maximum 10)")
    
    # Generate configuration summary
    config_summary = {
        "vps_url": vps_url or 'NOT_CONFIGURED',
        "api_key_configured": bool(api_key),
        "api_key_length": len(api_key) if api_key else 0,
        "timeout": timeout,
        "retry_attempts": retry_attempts,
        "url_protocol": "HTTPS" if vps_url.startswith('https://') else "HTTP" if vps_url.startswith('http://') else "UNKNOWN",
        "environment": "PRODUCTION" if vps_url.startswith('https://') else "DEVELOPMENT"
    }
    
    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "configuration": config_summary,
        "recommendations": [
            "Use HTTPS URLs for production environments",
            "Ensure API keys are at least 32 characters long",
            "Set timeout to at least 15 seconds for reliable email processing",
            "Use 3-5 retry attempts for optimal reliability"
        ]
    }


def create_campaign_summary(payload: Dict, simulation_id: str) -> Dict:
    """
    Create a comprehensive campaign summary for logging and analytics
    
    Args:
        payload: Campaign payload data
        simulation_id: Campaign simulation ID
        
    Returns:
        Dictionary with campaign analytics data
    """
    recipients = payload.get("recipients", [])
    
    # Analyze recipient data
    departments = list(set(r.get("department", "Unknown") for r in recipients))
    domains = list(set(r.get("email", "").split("@")[1] if "@" in r.get("email", "") else "Unknown" for r in recipients))
    
    return {
        "campaign_metadata": {
            "simulation_id": simulation_id,
            "campaign_name": payload.get("campaign_name", f"Campaign-{simulation_id}"),
            "subject": payload.get("subject", ""),
            "created_at": datetime.now().isoformat(),
            "source": "django-backend"
        },
        "recipient_analytics": {
            "total_count": len(recipients),
            "departments": departments,
            "email_domains": domains,
            "department_counts": {dept: sum(1 for r in recipients if r.get("department") == dept) for dept in departments}
        },
        "campaign_settings": {
            "risk_level": payload.get("risk_level", "medium"),
            "priority": payload.get("priority", "normal"),
            "department": payload.get("department", ""),
            "organization_id": payload.get("organization_id", "")
        }
    }