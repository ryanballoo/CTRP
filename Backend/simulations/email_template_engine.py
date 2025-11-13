"""
Professional Email Template System for Enhanced Phishing Simulations
==================================================================

This module provides professional email templates and sender profiles
to make phishing simulations more realistic and effective.

Template Types:
- corporate_urgent: Time-sensitive business requests
- hr_notification: HR-related communications
- shipping_alert: Package delivery notifications
- social_media: Social platform security alerts
- it_security: IT security notifications
- finance_request: Financial department communications

Sender Profiles:
- dtc_taxi: Transportation company profile
- corporate_generic: Generic corporate sender
- hr_team: Human resources department
- it_security: IT security team
- shipping_company: Logistics/shipping company
- social_platform: Social media platform
"""

import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class EmailTemplateEngine:
    """Professional email template generator with multiple template types"""
    
    # Template type mappings
    TEMPLATE_TYPES = {
        'corporate_urgent': 'Corporate Urgent Request',
        'hr_notification': 'HR Department Notice', 
        'shipping_alert': 'Shipping/Delivery Alert',
        'social_media': 'Social Media Security',
        'it_security': 'IT Security Notice',
        'finance_request': 'Finance Department Request',
        'default': 'Professional Communication'
    }
    
    # Sender profile configurations
    SENDER_PROFILES = {
        'dtc_taxi': {
            'display_name': 'DTC Taxi Services',
            'company_name': 'Dubai Taxi Corporation',
            'domain_hint': 'dtc-taxi.ae',
            'industry': 'transportation',
            'color_scheme': '#FF6B35'  # Orange
        },
        'corporate_generic': {
            'display_name': 'Corporate Communications',
            'company_name': 'Corporate Services',
            'domain_hint': 'corp-services.com',
            'industry': 'business',
            'color_scheme': '#2E86AB'  # Blue
        },
        'hr_team': {
            'display_name': 'Human Resources',
            'company_name': 'HR Department',
            'domain_hint': 'hr-portal.com',
            'industry': 'human_resources',
            'color_scheme': '#A23B72'  # Purple
        },
        'it_security': {
            'display_name': 'IT Security Team',
            'company_name': 'Information Security',
            'domain_hint': 'it-security.net',
            'industry': 'technology',
            'color_scheme': '#F18F01'  # Amber
        },
        'shipping_company': {
            'display_name': 'Express Delivery Services',
            'company_name': 'Global Shipping Corp',
            'domain_hint': 'express-delivery.com',
            'industry': 'logistics',
            'color_scheme': '#C73E1D'  # Red
        },
        'social_platform': {
            'display_name': 'Social Security Team',
            'company_name': 'Social Network Platform',
            'domain_hint': 'social-platform.com',
            'industry': 'social_media',
            'color_scheme': '#0066CC'  # Social Blue
        }
    }

    def detect_template_type(self, content: Dict) -> str:
        """
        Automatically detect appropriate template type based on content
        
        Args:
            content: Dictionary containing 'subject' and 'body' text
            
        Returns:
            Template type identifier
        """
        subject = content.get('subject', '').lower()
        body = content.get('body', '').lower()
        combined_text = f"{subject} {body}"
        
        # Define keyword patterns for each template type
        patterns = {
            'corporate_urgent': [
                'urgent', 'immediate', 'asap', 'deadline', 'time-sensitive',
                'payment', 'invoice', 'account', 'verify', 'expire'
            ],
            'hr_notification': [
                'hr', 'human resources', 'employee', 'benefits', 'payroll',
                'policy', 'handbook', 'training', 'compliance', 'password reset'
            ],
            'shipping_alert': [
                'shipping', 'delivery', 'package', 'parcel', 'tracking',
                'courier', 'fedex', 'ups', 'dhl', 'delivery failed'
            ],
            'social_media': [
                'linkedin', 'facebook', 'twitter', 'instagram', 'social',
                'connection', 'profile', 'network', 'message', 'notification'
            ],
            'it_security': [
                'security', 'password', 'login', 'authentication', 'access',
                'system', 'it', 'technical', 'maintenance', 'update'
            ],
            'finance_request': [
                'finance', 'accounting', 'financial', 'budget', 'expense',
                'reimbursement', 'tax', 'banking', 'transfer', 'payment'
            ]
        }
        
        # Score each template type
        scores = {}
        for template_type, keywords in patterns.items():
            score = sum(1 for keyword in keywords if keyword in combined_text)
            scores[template_type] = score
        
        # Return template type with highest score, or default
        if scores and max(scores.values()) > 0:
            return max(scores, key=scores.get)
        
        return 'default'
    
    def detect_sender_profile(self, content: Dict, template_type: str) -> str:
        """
        Determine appropriate sender profile based on content and template type
        
        Args:
            content: Email content dictionary
            template_type: Detected or specified template type
            
        Returns:
            Sender profile identifier
        """
        combined_text = f"{content.get('subject', '')} {content.get('body', '')}".lower()
        
        # Template type to sender profile mappings
        template_to_sender = {
            'corporate_urgent': 'corporate_generic',
            'hr_notification': 'hr_team',
            'shipping_alert': 'shipping_company',
            'social_media': 'social_platform',
            'it_security': 'it_security',
            'finance_request': 'corporate_generic'
        }
        
        # Check for specific sender indicators
        if any(keyword in combined_text for keyword in ['taxi', 'transport', 'ride', 'dtc']):
            return 'dtc_taxi'
        
        # Use template-based mapping
        return template_to_sender.get(template_type, 'corporate_generic')
    
    def generate_professional_html(self, 
                                 subject: str, 
                                 body: str,
                                 template_type: str = 'default',
                                 sender_profile: str = 'corporate_generic',
                                 recipient_data: Optional[Dict] = None) -> str:
        """
        Generate professional HTML email using specified template and sender profile
        
        Args:
            subject: Email subject line
            body: Email body content (plain text or basic HTML)
            template_type: Template type identifier
            sender_profile: Sender profile identifier  
            recipient_data: Optional recipient personalization data
            
        Returns:
            Professional HTML email content
        """
        try:
            # Get sender profile configuration
            sender_config = self.SENDER_PROFILES.get(sender_profile, self.SENDER_PROFILES['corporate_generic'])
            
            # Clean and prepare body content
            clean_body = self._prepare_body_content(body)
            
            # Get template-specific styling
            template_styles = self._get_template_styles(template_type, sender_config)
            
            # Generate HTML based on template type
            if template_type == 'corporate_urgent':
                html_content = self._generate_corporate_urgent_template(
                    subject, clean_body, sender_config, template_styles, recipient_data
                )
            elif template_type == 'hr_notification':
                html_content = self._generate_hr_notification_template(
                    subject, clean_body, sender_config, template_styles, recipient_data
                )
            elif template_type == 'shipping_alert':
                html_content = self._generate_shipping_alert_template(
                    subject, clean_body, sender_config, template_styles, recipient_data
                )
            elif template_type == 'social_media':
                html_content = self._generate_social_media_template(
                    subject, clean_body, sender_config, template_styles, recipient_data
                )
            elif template_type == 'it_security':
                html_content = self._generate_it_security_template(
                    subject, clean_body, sender_config, template_styles, recipient_data
                )
            elif template_type == 'finance_request':
                html_content = self._generate_finance_request_template(
                    subject, clean_body, sender_config, template_styles, recipient_data
                )
            else:
                # Default professional template
                html_content = self._generate_default_template(
                    subject, clean_body, sender_config, template_styles, recipient_data
                )
                
            logger.info(f"📧 Generated {template_type} template with {sender_profile} sender profile")
            return html_content
            
        except Exception as e:
            logger.error(f"❌ Error generating HTML template: {e}")
            # Fallback to basic HTML
            return self._generate_fallback_html(subject, body)
    
    def _prepare_body_content(self, body: str) -> str:
        """Clean and prepare body content for HTML insertion"""
        if not body:
            return ""
            
        # If already HTML, extract text content for template insertion
        if body.strip().startswith('<'):
            # Simple HTML tag removal for template insertion
            clean_body = re.sub(r'<[^>]+>', '', body)
            clean_body = clean_body.replace('&nbsp;', ' ').replace('&amp;', '&')
        else:
            clean_body = body
        
        # Convert line breaks to paragraphs
        paragraphs = [p.strip() for p in clean_body.split('\n\n') if p.strip()]
        if not paragraphs:
            paragraphs = [p.strip() for p in clean_body.split('\n') if p.strip()]
        
        return paragraphs
    
    def _get_template_styles(self, template_type: str, sender_config: Dict) -> Dict:
        """Get template-specific styling configuration"""
        base_styles = {
            'primary_color': sender_config.get('color_scheme', '#2E86AB'),
            'font_family': '"Segoe UI", Tahoma, Geneva, Verdana, sans-serif',
            'background_color': '#f8f9fa',
            'container_bg': '#ffffff',
            'text_color': '#333333',
            'border_color': '#e9ecef'
        }
        
        # Template-specific style overrides
        template_overrides = {
            'corporate_urgent': {
                'accent_color': '#dc3545',  # Red accent for urgency
                'border_left': '4px solid #dc3545'
            },
            'hr_notification': {
                'accent_color': '#6f42c1',  # Purple accent
                'border_left': '4px solid #6f42c1'
            },
            'shipping_alert': {
                'accent_color': '#fd7e14',  # Orange accent
                'border_left': '4px solid #fd7e14'
            },
            'social_media': {
                'accent_color': '#0d6efd',  # Blue accent
                'border_left': '4px solid #0d6efd'
            },
            'it_security': {
                'accent_color': '#198754',  # Green accent
                'border_left': '4px solid #198754'
            },
            'finance_request': {
                'accent_color': '#0dcaf0',  # Cyan accent
                'border_left': '4px solid #0dcaf0'
            }
        }
        
        # Merge base styles with template-specific overrides
        overrides = template_overrides.get(template_type, {})
        return {**base_styles, **overrides}
    
    def _generate_corporate_urgent_template(self, subject: str, body_paragraphs: List[str], 
                                          sender_config: Dict, styles: Dict, 
                                          recipient_data: Optional[Dict]) -> str:
        """Generate corporate urgent request template"""
        
        recipient_name = recipient_data.get('name', 'Valued Team Member') if recipient_data else 'Valued Team Member'
        company_name = sender_config.get('company_name', 'Corporate Services')
        
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; font-family: {styles['font_family']}; background-color: {styles['background_color']}; color: {styles['text_color']};">
    <div style="max-width: 600px; margin: 20px auto; background-color: {styles['container_bg']}; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">
        <!-- Header -->
        <div style="background: linear-gradient(135deg, {styles['primary_color']} 0%, {styles.get('accent_color', styles['primary_color'])} 100%); padding: 25px 30px; text-align: center;">
            <h1 style="margin: 0; color: white; font-size: 24px; font-weight: 600;">{company_name}</h1>
            <p style="margin: 5px 0 0 0; color: rgba(255,255,255,0.9); font-size: 14px;">URGENT BUSINESS COMMUNICATION</p>
        </div>
        
        <!-- Priority Banner -->
        <div style="background-color: {styles.get('accent_color', '#dc3545')}; color: white; text-align: center; padding: 12px; font-weight: bold; font-size: 14px;">
            🚨 IMMEDIATE ATTENTION REQUIRED
        </div>
        
        <!-- Content -->
        <div style="padding: 30px; {styles.get('border_left', '')}">
            <p style="margin: 0 0 20px 0; font-size: 16px; font-weight: 600; color: {styles['text_color']};">
                Dear {recipient_name},
            </p>
            
            {body_html}
            
            <div style="margin: 25px 0; padding: 20px; background-color: #fff3cd; border: 1px solid #ffeeba; border-radius: 6px; border-left: 4px solid {styles.get('accent_color', '#dc3545')};">
                <p style="margin: 0; font-weight: 600; color: #856404;">⏰ Time-Sensitive Action Required</p>
                <p style="margin: 5px 0 0 0; color: #856404; font-size: 14px;">Please respond promptly to avoid any service disruption.</p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; background-color: {styles.get('accent_color', '#dc3545')}; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: 600; font-size: 16px;">Take Action Now</a>
            </div>
            
            <p style="margin: 25px 0 0 0; color: #666; font-size: 14px;">
                Best regards,<br>
                <strong>{sender_config.get('display_name', 'Corporate Team')}</strong><br>
                {company_name}
            </p>
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 30px; text-align: center; border-top: 1px solid {styles['border_color']};">
            <p style="margin: 0; color: #6c757d; font-size: 12px;">
                This is an automated message from {company_name}. Please do not reply to this email.<br>
                For assistance, contact support at {sender_config.get('domain_hint', 'support@company.com')}
            </p>
        </div>
    </div>
</body>
</html>"""

    def _generate_hr_notification_template(self, subject: str, body_paragraphs: List[str], 
                                         sender_config: Dict, styles: Dict, 
                                         recipient_data: Optional[Dict]) -> str:
        """Generate HR notification template"""
        
        recipient_name = recipient_data.get('name', 'Team Member') if recipient_data else 'Team Member'
        company_name = sender_config.get('company_name', 'HR Department')
        
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; font-family: {styles['font_family']}; background-color: {styles['background_color']}; color: {styles['text_color']};">
    <div style="max-width: 600px; margin: 20px auto; background-color: {styles['container_bg']}; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">
        <!-- Header -->
        <div style="background-color: {styles['primary_color']}; padding: 25px 30px; text-align: center;">
            <h1 style="margin: 0; color: white; font-size: 22px; font-weight: 600;">👥 Human Resources</h1>
            <p style="margin: 5px 0 0 0; color: rgba(255,255,255,0.9); font-size: 14px;">{company_name}</p>
        </div>
        
        <!-- Content -->
        <div style="padding: 30px; {styles.get('border_left', '')}">
            <p style="margin: 0 0 20px 0; font-size: 16px; color: {styles['text_color']};">
                Hello {recipient_name},
            </p>
            
            {body_html}
            
            <div style="margin: 25px 0; padding: 20px; background-color: #e7f3ff; border: 1px solid #b8daff; border-radius: 6px;">
                <p style="margin: 0; font-weight: 600; color: #004085;">📋 HR Policy Reminder</p>
                <p style="margin: 5px 0 0 0; color: #004085; font-size: 14px;">Please ensure compliance with company policies and procedures.</p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; background-color: {styles.get('accent_color', styles['primary_color'])}; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: 600;">Access HR Portal</a>
            </div>
            
            <p style="margin: 25px 0 0 0; color: #666; font-size: 14px;">
                Best regards,<br>
                <strong>{sender_config.get('display_name', 'HR Team')}</strong><br>
                {company_name}
            </p>
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 30px; text-align: center; border-top: 1px solid {styles['border_color']};">
            <p style="margin: 0; color: #6c757d; font-size: 12px;">
                Confidential HR Communication - {company_name}<br>
                Questions? Contact HR at {sender_config.get('domain_hint', 'hr@company.com')}
            </p>
        </div>
    </div>
</body>
</html>"""

    def _generate_shipping_alert_template(self, subject: str, body_paragraphs: List[str], 
                                        sender_config: Dict, styles: Dict, 
                                        recipient_data: Optional[Dict]) -> str:
        """Generate shipping/delivery alert template"""
        
        recipient_name = recipient_data.get('name', 'Customer') if recipient_data else 'Customer'
        company_name = sender_config.get('company_name', 'Express Delivery')
        
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; font-family: {styles['font_family']}; background-color: {styles['background_color']}; color: {styles['text_color']};">
    <div style="max-width: 600px; margin: 20px auto; background-color: {styles['container_bg']}; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">
        <!-- Header -->
        <div style="background-color: {styles['primary_color']}; padding: 25px 30px; text-align: center;">
            <h1 style="margin: 0; color: white; font-size: 22px; font-weight: 600;">📦 {company_name}</h1>
            <p style="margin: 5px 0 0 0; color: rgba(255,255,255,0.9); font-size: 14px;">Delivery Services</p>
        </div>
        
        <!-- Tracking Banner -->
        <div style="background-color: {styles.get('accent_color', '#fd7e14')}; color: white; text-align: center; padding: 12px; font-weight: bold;">
            📍 PACKAGE UPDATE NOTIFICATION
        </div>
        
        <!-- Content -->
        <div style="padding: 30px; {styles.get('border_left', '')}">
            <p style="margin: 0 0 20px 0; font-size: 16px; color: {styles['text_color']};">
                Dear {recipient_name},
            </p>
            
            {body_html}
            
            <div style="margin: 25px 0; padding: 20px; background-color: #fff8e1; border: 1px solid #ffecb3; border-radius: 6px;">
                <p style="margin: 0; font-weight: 600; color: #e65100;">📋 Tracking Information</p>
                <p style="margin: 5px 0 0 0; color: #e65100; font-size: 14px;">Tracking ID: #DL{datetime.now().strftime('%Y%m%d')}001</p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; background-color: {styles.get('accent_color', '#fd7e14')}; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: 600;">Track Package</a>
            </div>
            
            <p style="margin: 25px 0 0 0; color: #666; font-size: 14px;">
                Best regards,<br>
                <strong>{sender_config.get('display_name', 'Delivery Team')}</strong><br>
                {company_name}
            </p>
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 30px; text-align: center; border-top: 1px solid {styles['border_color']};">
            <p style="margin: 0; color: #6c757d; font-size: 12px;">
                © {datetime.now().year} {company_name}. All rights reserved.<br>
                Support: {sender_config.get('domain_hint', 'support@delivery.com')} | 1-800-DELIVERY
            </p>
        </div>
    </div>
</body>
</html>"""

    def _generate_social_media_template(self, subject: str, body_paragraphs: List[str], 
                                      sender_config: Dict, styles: Dict, 
                                      recipient_data: Optional[Dict]) -> str:
        """Generate social media platform template"""
        
        recipient_name = recipient_data.get('name', 'User') if recipient_data else 'User'
        platform_name = sender_config.get('company_name', 'Social Network')
        
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; font-family: {styles['font_family']}; background-color: {styles['background_color']}; color: {styles['text_color']};">
    <div style="max-width: 600px; margin: 20px auto; background-color: {styles['container_bg']}; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">
        <!-- Header -->
        <div style="background-color: {styles['primary_color']}; padding: 25px 30px; text-align: center;">
            <h1 style="margin: 0; color: white; font-size: 22px; font-weight: 600;">🔗 {platform_name}</h1>
            <p style="margin: 5px 0 0 0; color: rgba(255,255,255,0.9); font-size: 14px;">Security Notification</p>
        </div>
        
        <!-- Content -->
        <div style="padding: 30px; {styles.get('border_left', '')}">
            <p style="margin: 0 0 20px 0; font-size: 16px; color: {styles['text_color']};">
                Hi {recipient_name},
            </p>
            
            {body_html}
            
            <div style="margin: 25px 0; padding: 20px; background-color: #f0f8ff; border: 1px solid #b3d9ff; border-radius: 6px;">
                <p style="margin: 0; font-weight: 600; color: #0056b3;">🔒 Account Security</p>
                <p style="margin: 5px 0 0 0; color: #0056b3; font-size: 14px;">Keep your account secure by verifying this activity.</p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; background-color: {styles.get('accent_color', styles['primary_color'])}; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: 600;">Verify Activity</a>
            </div>
            
            <p style="margin: 25px 0 0 0; color: #666; font-size: 14px;">
                Thanks,<br>
                <strong>The {platform_name} Security Team</strong>
            </p>
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 30px; text-align: center; border-top: 1px solid {styles['border_color']};">
            <p style="margin: 0; color: #6c757d; font-size: 12px;">
                © {datetime.now().year} {platform_name}. This email was sent to maintain account security.<br>
                Help Center: {sender_config.get('domain_hint', 'help@platform.com')}
            </p>
        </div>
    </div>
</body>
</html>"""

    def _generate_it_security_template(self, subject: str, body_paragraphs: List[str], 
                                     sender_config: Dict, styles: Dict, 
                                     recipient_data: Optional[Dict]) -> str:
        """Generate IT security notification template"""
        
        recipient_name = recipient_data.get('name', 'User') if recipient_data else 'User'
        company_name = sender_config.get('company_name', 'IT Security')
        
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; font-family: {styles['font_family']}; background-color: {styles['background_color']}; color: {styles['text_color']};">
    <div style="max-width: 600px; margin: 20px auto; background-color: {styles['container_bg']}; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">
        <!-- Header -->
        <div style="background-color: {styles['primary_color']}; padding: 25px 30px; text-align: center;">
            <h1 style="margin: 0; color: white; font-size: 22px; font-weight: 600;">🔒 {company_name}</h1>
            <p style="margin: 5px 0 0 0; color: rgba(255,255,255,0.9); font-size: 14px;">Information Security Team</p>
        </div>
        
        <!-- Security Alert Banner -->
        <div style="background-color: {styles.get('accent_color', '#198754')}; color: white; text-align: center; padding: 12px; font-weight: bold;">
            🛡️ SECURITY NOTIFICATION
        </div>
        
        <!-- Content -->
        <div style="padding: 30px; {styles.get('border_left', '')}">
            <p style="margin: 0 0 20px 0; font-size: 16px; color: {styles['text_color']};">
                Dear {recipient_name},
            </p>
            
            {body_html}
            
            <div style="margin: 25px 0; padding: 20px; background-color: #e8f5e8; border: 1px solid #c3e6c3; border-radius: 6px;">
                <p style="margin: 0; font-weight: 600; color: #2d5a2d;">🔐 Security Reminder</p>
                <p style="margin: 5px 0 0 0; color: #2d5a2d; font-size: 14px;">Always verify security requests through official channels.</p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; background-color: {styles.get('accent_color', '#198754')}; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: 600;">Security Portal</a>
            </div>
            
            <p style="margin: 25px 0 0 0; color: #666; font-size: 14px;">
                Best regards,<br>
                <strong>{sender_config.get('display_name', 'IT Security Team')}</strong><br>
                {company_name}
            </p>
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 30px; text-align: center; border-top: 1px solid {styles['border_color']};">
            <p style="margin: 0; color: #6c757d; font-size: 12px;">
                Security Notice - {company_name}<br>
                IT Helpdesk: {sender_config.get('domain_hint', 'security@company.com')} | Ext. 4357
            </p>
        </div>
    </div>
</body>
</html>"""

    def _generate_finance_request_template(self, subject: str, body_paragraphs: List[str], 
                                         sender_config: Dict, styles: Dict, 
                                         recipient_data: Optional[Dict]) -> str:
        """Generate finance department request template"""
        
        recipient_name = recipient_data.get('name', 'Team Member') if recipient_data else 'Team Member'
        company_name = sender_config.get('company_name', 'Finance Department')
        
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; font-family: {styles['font_family']}; background-color: {styles['background_color']}; color: {styles['text_color']};">
    <div style="max-width: 600px; margin: 20px auto; background-color: {styles['container_bg']}; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">
        <!-- Header -->
        <div style="background-color: {styles['primary_color']}; padding: 25px 30px; text-align: center;">
            <h1 style="margin: 0; color: white; font-size: 22px; font-weight: 600;">💰 {company_name}</h1>
            <p style="margin: 5px 0 0 0; color: rgba(255,255,255,0.9); font-size: 14px;">Financial Services</p>
        </div>
        
        <!-- Content -->
        <div style="padding: 30px; {styles.get('border_left', '')}">
            <p style="margin: 0 0 20px 0; font-size: 16px; color: {styles['text_color']};">
                Dear {recipient_name},
            </p>
            
            {body_html}
            
            <div style="margin: 25px 0; padding: 20px; background-color: #f0f9ff; border: 1px solid #b8e6ff; border-radius: 6px;">
                <p style="margin: 0; font-weight: 600; color: #0369a1;">📊 Financial Notice</p>
                <p style="margin: 5px 0 0 0; color: #0369a1; font-size: 14px;">Please review and respond promptly to maintain account status.</p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; background-color: {styles.get('accent_color', styles['primary_color'])}; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: 600;">Finance Portal</a>
            </div>
            
            <p style="margin: 25px 0 0 0; color: #666; font-size: 14px;">
                Sincerely,<br>
                <strong>{sender_config.get('display_name', 'Finance Team')}</strong><br>
                {company_name}
            </p>
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 30px; text-align: center; border-top: 1px solid {styles['border_color']};">
            <p style="margin: 0; color: #6c757d; font-size: 12px;">
                Confidential Financial Communication - {company_name}<br>
                Accounting: {sender_config.get('domain_hint', 'finance@company.com')} | Phone: (555) 123-4567
            </p>
        </div>
    </div>
</body>
</html>"""

    def _generate_default_template(self, subject: str, body_paragraphs: List[str], 
                                 sender_config: Dict, styles: Dict, 
                                 recipient_data: Optional[Dict]) -> str:
        """Generate default professional template"""
        
        recipient_name = recipient_data.get('name', 'Recipient') if recipient_data else 'Recipient'
        company_name = sender_config.get('company_name', 'Professional Services')
        
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; font-family: {styles['font_family']}; background-color: {styles['background_color']}; color: {styles['text_color']};">
    <div style="max-width: 600px; margin: 20px auto; background-color: {styles['container_bg']}; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden;">
        <!-- Header -->
        <div style="background-color: {styles['primary_color']}; padding: 25px 30px; text-align: center;">
            <h1 style="margin: 0; color: white; font-size: 22px; font-weight: 600;">{company_name}</h1>
            <p style="margin: 5px 0 0 0; color: rgba(255,255,255,0.9); font-size: 14px;">Professional Communication</p>
        </div>
        
        <!-- Content -->
        <div style="padding: 30px;">
            <p style="margin: 0 0 20px 0; font-size: 16px; color: {styles['text_color']};">
                Dear {recipient_name},
            </p>
            
            {body_html}
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; background-color: {styles['primary_color']}; color: white; padding: 12px 25px; text-decoration: none; border-radius: 6px; font-weight: 600;">Learn More</a>
            </div>
            
            <p style="margin: 25px 0 0 0; color: #666; font-size: 14px;">
                Best regards,<br>
                <strong>{sender_config.get('display_name', 'Professional Team')}</strong><br>
                {company_name}
            </p>
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 30px; text-align: center; border-top: 1px solid {styles['border_color']};">
            <p style="margin: 0; color: #6c757d; font-size: 12px;">
                © {datetime.now().year} {company_name}. Professional services.<br>
                Contact: {sender_config.get('domain_hint', 'contact@company.com')}
            </p>
        </div>
    </div>
</body>
</html>"""

    def _generate_fallback_html(self, subject: str, body: str) -> str:
        """Generate basic fallback HTML if template generation fails"""
        
        clean_body = body.replace('\n', '<br>') if body else "Email content not available."
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 20px; font-family: Arial, sans-serif; line-height: 1.6; color: #333; background-color: #f4f4f4;">
    <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
        <h2 style="color: #2E86AB; margin-bottom: 20px;">{subject}</h2>
        <div>{clean_body}</div>
        <br>
        <p style="color: #666; font-size: 14px; margin-top: 30px;">
            Best regards,<br>
            Professional Services Team
        </p>
    </div>
</body>
</html>"""