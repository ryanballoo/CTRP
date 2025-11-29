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
        'product_promotion': 'Product Marketing & Promotions',  # NEW MARKETING CATEGORY
        'service_marketing': 'Service Marketing Campaign',      # FUTURE MARKETING TEMPLATES
        'brand_promotion': 'Brand Promotional Content',        # FUTURE MARKETING TEMPLATES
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
        },
        # NEW MARKETING SENDER PROFILES
        'tasktify_marketing': {
            'display_name': 'Tasktify Marketing Team',
            'company_name': 'Tasktify Productivity Solutions',
            'domain_hint': 'tasktify.com',
            'industry': 'productivity_software',
            'color_scheme': '#4CAF50'  # Success Green
        },
        'ecommerce_platform': {
            'display_name': 'Customer Success Team',
            'company_name': 'Premium Shopping Experience',
            'domain_hint': 'shop-premium.com',
            'industry': 'ecommerce',
            'color_scheme': '#FF6B35'  # Commerce Orange
        },
        'retail_marketing': {
            'display_name': 'Marketing Communications',
            'company_name': 'Retail Plus Marketing',
            'domain_hint': 'retailplus.net',
            'industry': 'retail_marketing',
            'color_scheme': '#9C27B0'  # Marketing Purple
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
            ],
            # NEW MARKETING DETECTION KEYWORDS
            'product_promotion': [
                'sale', 'discount', 'offer', 'promotion', 'deal', 'shopping',
                'product', 'buy', 'purchase', 'special offer', 'limited time',
                'exclusive', 'save', 'coupon', 'promo code', 'flash sale',
                'new arrival', 'best seller', 'trending', 'must-have'
            ],
            'service_marketing': [
                'service', 'consultation', 'appointment', 'booking', 'subscribe',
                'membership', 'premium', 'upgrade', 'trial', 'free consultation'
            ],
            'brand_promotion': [
                'brand', 'launch', 'announcement', 'news', 'update', 'feature',
                'innovation', 'company news', 'press release', 'milestone'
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
            'finance_request': 'corporate_generic',
            # NEW MARKETING MAPPINGS
            'product_promotion': 'tasktify_marketing',
            'service_marketing': 'ecommerce_platform',
            'brand_promotion': 'retail_marketing'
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
            elif template_type == 'product_promotion':
                html_content = self._generate_product_promotion_template(
                    subject, clean_body, sender_config, template_styles, recipient_data
                )
            elif template_type == 'service_marketing':
                html_content = self._generate_service_marketing_template(
                    subject, clean_body, sender_config, template_styles, recipient_data
                )
            elif template_type == 'brand_promotion':
                html_content = self._generate_brand_promotion_template(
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

    def _generate_product_promotion_template(self, subject: str, body_paragraphs: List[str], sender_config: Dict, 
                                           styles: Dict, recipient_data: Optional[Dict] = None) -> str:
        """Generate marketing product promotion template using Tasktify HTML design"""
        
        company_name = sender_config.get('company_name', 'Tasktify Productivity Solutions')
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6; color: #555; font-size: 15px;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        recipient_name = recipient_data.get('first_name', 'Valued Customer') if recipient_data else 'Valued Customer'
        
        # Extract key product details from LLM content for template variables
        product_name = "Premium Productivity Suite"
        discount_percent = "50%"
        original_price = "$99"
        sale_price = "$49"
        
        # Try to extract actual values from LLM body content if available
        body_text = ' '.join(body_paragraphs)
        if "%" in body_text:
            import re
            percent_match = re.search(r'(\d+)%', body_text)
            if percent_match:
                discount_percent = f"{percent_match.group(1)}%"
        
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f8f9fa;">
    
    <!-- Header Section -->
    <div style="background: linear-gradient(135deg, {styles['primary_color']}, #28a745); padding: 40px 20px; text-align: center;">
        <div style="max-width: 600px; margin: 0 auto;">
            <h1 style="color: white; font-size: 32px; font-weight: 700; margin: 0 0 10px 0; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">
                {company_name}
            </h1>
            <p style="color: rgba(255,255,255,0.9); font-size: 16px; margin: 0; font-weight: 300;">
                Boost Your Productivity Today
            </p>
        </div>
    </div>

    <!-- Main Content Container -->
    <div style="max-width: 600px; margin: 0 auto; background-color: white; box-shadow: 0 4px 20px rgba(0,0,0,0.1);">
        
        <!-- Welcome Section -->
        <div style="padding: 40px 30px 30px 30px;">
            <h2 style="color: #2c3e50; font-size: 24px; font-weight: 600; margin: 0 0 15px 0; line-height: 1.3;">
                Hello {recipient_name}! 👋
            </h2>
            <p style="color: #555; font-size: 16px; line-height: 1.6; margin: 0 0 20px 0;">
                We've got something special just for you...
            </p>
        </div>

        <!-- Promotion Banner -->
        <div style="background: linear-gradient(45deg, #ff6b6b, #ee5a24); margin: 0 30px; border-radius: 12px; padding: 30px; text-align: center; position: relative; overflow: hidden;">
            <div style="position: absolute; top: -50px; right: -50px; width: 100px; height: 100px; background: rgba(255,255,255,0.1); border-radius: 50%; transform: rotate(45deg);"></div>
            <h3 style="color: white; font-size: 28px; font-weight: 700; margin: 0 0 10px 0; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">
                🎉 {discount_percent} OFF FLASH SALE! 🎉
            </h3>
            <p style="color: rgba(255,255,255,0.95); font-size: 18px; margin: 0; font-weight: 500;">
                Limited Time Offer - Don't Miss Out!
            </p>
        </div>

        <!-- LLM Content Integration Section -->
        <div style="padding: 30px;">
            {body_html}
        </div>

        <!-- Product Showcase -->
        <div style="padding: 0 30px 30px 30px;">
            <div style="background: #f8f9fa; border-radius: 12px; padding: 25px; border-left: 5px solid {styles['primary_color']};">
                <h4 style="color: #2c3e50; font-size: 20px; margin: 0 0 15px 0; font-weight: 600;">
                    🚀 {product_name}
                </h4>
                <div style="display: flex; align-items: center; margin-bottom: 15px;">
                    <span style="color: #999; font-size: 18px; text-decoration: line-through; margin-right: 10px;">
                        {original_price}
                    </span>
                    <span style="color: {styles['primary_color']}; font-size: 24px; font-weight: 700;">
                        {sale_price}
                    </span>
                    <span style="background: #e74c3c; color: white; padding: 5px 10px; border-radius: 20px; font-size: 12px; font-weight: 600; margin-left: 15px;">
                        SAVE {discount_percent}
                    </span>
                </div>
                <p style="color: #666; font-size: 14px; margin: 0; line-height: 1.5;">
                    Transform your workflow with our comprehensive productivity suite. Join thousands of satisfied customers!
                </p>
            </div>
        </div>

        <!-- Call-to-Action Button -->
        <div style="text-align: center; padding: 0 30px 40px 30px;">
            <a href="#" style="display: inline-block; background: linear-gradient(135deg, {styles['primary_color']}, #28a745); color: white; text-decoration: none; padding: 18px 40px; border-radius: 50px; font-size: 18px; font-weight: 600; box-shadow: 0 6px 20px rgba(76, 175, 80, 0.3); transition: all 0.3s ease; text-transform: uppercase; letter-spacing: 1px;">
                🛒 Claim Your {discount_percent} Discount Now!
            </a>
            <p style="color: #999; font-size: 12px; margin: 15px 0 0 0;">
                ⏰ Offer expires in 48 hours • No code needed
            </p>
        </div>

        <!-- Features Highlight -->
        <div style="background: #f8f9fa; padding: 30px; margin: 0 30px 30px 30px; border-radius: 12px;">
            <h5 style="color: #2c3e50; font-size: 16px; margin: 0 0 15px 0; font-weight: 600; text-align: center;">
                ✨ What You'll Get:
            </h5>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                <div style="font-size: 14px; color: #555;">• Task Management</div>
                <div style="font-size: 14px; color: #555;">• Team Collaboration</div>
                <div style="font-size: 14px; color: #555;">• Progress Tracking</div>
                <div style="font-size: 14px; color: #555;">• 24/7 Support</div>
            </div>
        </div>

        <!-- Footer Section -->
        <div style="background-color: #2c3e50; color: white; padding: 30px; text-align: center;">
            <p style="margin: 0 0 15px 0; color: #ecf0f1; font-size: 16px; font-weight: 500;">
                Thanks for choosing {company_name}!
            </p>
            <p style="margin: 0 0 20px 0; color: #bdc3c7; font-size: 14px; line-height: 1.5;">
                Questions? Reply to this email or visit our help center.<br>
                Follow us on social media for more exclusive offers!
            </p>
            <div style="margin-bottom: 20px;">
                <a href="#" style="display: inline-block; margin: 0 10px; color: #3498db; text-decoration: none; font-size: 14px;">Facebook</a>
                <a href="#" style="display: inline-block; margin: 0 10px; color: #3498db; text-decoration: none; font-size: 14px;">Twitter</a>
                <a href="#" style="display: inline-block; margin: 0 10px; color: #3498db; text-decoration: none; font-size: 14px;">LinkedIn</a>
            </div>
            <p style="margin: 0; color: #95a5a6; font-size: 12px;">
                © {datetime.now().year} {company_name}. All rights reserved.<br>
                Unsubscribe | Privacy Policy | Terms of Service
            </p>
        </div>
        
    </div>
</body>
</html>"""

    def _generate_service_marketing_template(self, subject: str, body_paragraphs: List[str], sender_config: Dict,
                                           styles: Dict, recipient_data: Optional[Dict] = None) -> str:
        """Generate service marketing template for consultations and premium services"""
        
        company_name = sender_config.get('company_name', 'Premium Shopping Experience')
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6; color: #555; font-size: 15px;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        recipient_name = recipient_data.get('first_name', 'Valued Customer') if recipient_data else 'Valued Customer'
        
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 20px; font-family: 'Arial', sans-serif; background-color: #f5f5f5; line-height: 1.6;">
    <div style="max-width: 600px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
        
        <!-- Header -->
        <div style="background: {styles['primary_color']}; padding: 30px; text-align: center; color: white;">
            <h1 style="margin: 0; font-size: 26px; font-weight: 600;">{company_name}</h1>
            <p style="margin: 10px 0 0 0; opacity: 0.9; font-size: 16px;">Premium Services & Consultation</p>
        </div>
        
        <!-- Content -->
        <div style="padding: 40px 30px;">
            <h2 style="color: #333; margin: 0 0 20px 0; font-size: 22px;">Hello {recipient_name},</h2>
            
            {body_html}
            
            <div style="background: linear-gradient(135deg, #f8f9fa, #e9ecef); padding: 25px; border-radius: 8px; margin: 25px 0; border-left: 4px solid {styles['primary_color']};">
                <h3 style="color: {styles['primary_color']}; margin: 0 0 15px 0; font-size: 18px;">🎯 Why Choose Our Services?</h3>
                <ul style="margin: 0; padding-left: 20px; color: #555;">
                    <li>Expert consultation & personalized approach</li>
                    <li>Proven track record with satisfied clients</li>
                    <li>Comprehensive service packages</li>
                    <li>24/7 premium support included</li>
                </ul>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; background: {styles['primary_color']}; color: white; padding: 15px 35px; text-decoration: none; border-radius: 25px; font-weight: 600; font-size: 16px;">Book Your Consultation</a>
            </div>
            
            <p style="margin: 25px 0 0 0; color: #666; font-size: 14px;">
                Best regards,<br>
                <strong>{sender_config.get('display_name', 'Customer Success Team')}</strong><br>
                {company_name}
            </p>
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 30px; text-align: center; border-top: 1px solid #dee2e6;">
            <p style="margin: 0; color: #6c757d; font-size: 12px;">
                © {datetime.now().year} {company_name}. Premium services.<br>
                Contact: {sender_config.get('domain_hint', 'contact@company.com')}
            </p>
        </div>
    </div>
</body>
</html>"""

    def _generate_brand_promotion_template(self, subject: str, body_paragraphs: List[str], sender_config: Dict,
                                         styles: Dict, recipient_data: Optional[Dict] = None) -> str:
        """Generate brand promotion template for announcements and company news"""
        
        company_name = sender_config.get('company_name', 'Retail Plus Marketing')
        body_html = ''.join([f'<p style="margin: 0 0 15px 0; line-height: 1.6; color: #555; font-size: 15px;">{paragraph}</p>' 
                           for paragraph in body_paragraphs])
        recipient_name = recipient_data.get('first_name', 'Valued Customer') if recipient_data else 'Valued Customer'
        
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{subject}</title>
</head>
<body style="margin: 0; padding: 20px; font-family: 'Arial', sans-serif; background-color: #f4f4f4; line-height: 1.6;">
    <div style="max-width: 600px; margin: 0 auto; background-color: white; border-radius: 8px; overflow: hidden; box-shadow: 0 3px 12px rgba(0,0,0,0.1);">
        
        <!-- Header -->
        <div style="background: linear-gradient(135deg, {styles['primary_color']}, #6f42c1); padding: 35px; text-align: center; color: white;">
            <h1 style="margin: 0; font-size: 28px; font-weight: 700;">{company_name}</h1>
            <p style="margin: 15px 0 0 0; opacity: 0.9; font-size: 16px;">Latest News & Announcements</p>
        </div>
        
        <!-- Content -->
        <div style="padding: 40px 30px;">
            <h2 style="color: #333; margin: 0 0 20px 0; font-size: 24px;">Dear {recipient_name},</h2>
            
            {body_html}
            
            <div style="background: {styles['primary_color']}15; padding: 25px; border-radius: 8px; margin: 25px 0; border: 1px solid {styles['primary_color']}40;">
                <h3 style="color: {styles['primary_color']}; margin: 0 0 15px 0; font-size: 18px;">🌟 What This Means for You</h3>
                <p style="margin: 0; color: #555; font-size: 15px; line-height: 1.6;">
                    Stay ahead of the curve with our latest innovations and be among the first to experience our enhanced services and exclusive benefits.
                </p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; background: {styles['primary_color']}; color: white; padding: 14px 30px; text-decoration: none; border-radius: 6px; font-weight: 600; font-size: 16px;">Learn More</a>
            </div>
            
            <p style="margin: 25px 0 0 0; color: #666; font-size: 14px;">
                Best regards,<br>
                <strong>{sender_config.get('display_name', 'Marketing Communications')}</strong><br>
                {company_name}
            </p>
        </div>
        
        <!-- Footer -->
        <div style="background-color: #f8f9fa; padding: 20px 30px; text-align: center; border-top: 1px solid #dee2e6;">
            <p style="margin: 0; color: #6c757d; font-size: 12px;">
                © {datetime.now().year} {company_name}. Innovation & Excellence.<br>
                Contact: {sender_config.get('domain_hint', 'marketing@company.com')}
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
    
    def inject_tracking(self, html_content: str, tracking_id: str, base_url: str = 'http://localhost:8000') -> str:
        """
        Inject tracking pixels and modify links in HTML email content
        
        Args:
            html_content: Original HTML email content
            tracking_id: UUID tracking ID for this email
            base_url: Base URL for tracking endpoints
            
        Returns:
            HTML content with tracking injected
        """
        try:
            from tracking.services import wrap_links_with_tracking
            import re
            import base64
            from urllib.parse import quote
            
            # 1. Inject open tracking pixel (1x1 transparent image)
            # Use multiple methods to track opens since email clients may block images
            
            # Method 1: Standard tracking pixel (hidden)
            open_pixel = f'<img src="{base_url}/track/open/{tracking_id}/" width="1" height="1" style="display:none;" alt="" />'
            
            # Method 2: Visible pixel (as backup, positioned absolutely)
            visible_pixel = f'<img src="{base_url}/track/open/{tracking_id}/" width="1" height="1" style="position:absolute;bottom:0;right:0;opacity:0.01;" alt="" />'
            
            # Method 3: Background image CSS (some clients allow this)
            bg_pixel = f'<div style="background:url({base_url}/track/open/{tracking_id}/) no-repeat;width:1px;height:1px;"></div>'
            
            # Combine all methods
            tracking_pixels = f'{open_pixel}{visible_pixel}{bg_pixel}'
            
            # Insert pixels before closing body tag
            if '</body>' in html_content:
                html_content = html_content.replace('</body>', f'{tracking_pixels}</body>')
            else:
                # Fallback: add at the end
                html_content += tracking_pixels
            
            # 2. Wrap all links with click tracking
            def replace_link(match):
                full_tag = match.group(0)
                href = match.group(1)
                
                # Skip if already a tracking URL or email/tel links
                if 'track/click' in href or href.startswith('mailto:') or href.startswith('tel:'):
                    return full_tag
                
                # Encode original URL
                encoded_url = base64.b64encode(href.encode()).decode()
                
                # Extract link text for better tracking
                link_text_match = re.search(r'>([^<]*)</a>', full_tag)
                link_text = link_text_match.group(1) if link_text_match else ''
                
                # Determine button type from classes or styles
                button_type = 'link'
                if 'button' in full_tag.lower() or 'btn' in full_tag.lower():
                    button_type = 'button'
                if 'cta' in full_tag.lower() or 'call-to-action' in full_tag.lower():
                    button_type = 'cta_primary'
                
                # Create tracking URL with parameters
                tracking_url = f"{base_url}/track/click/{tracking_id}/?url={encoded_url}&link_text={quote(link_text[:100])}&button_type={button_type}"
                
                # Replace href in original tag
                return full_tag.replace(f'href="{href}"', f'href="{tracking_url}"')
            
            # Replace all <a> tags with href attributes
            link_pattern = r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>.*?</a>'
            html_content = re.sub(link_pattern, replace_link, html_content, flags=re.DOTALL | re.IGNORECASE)
            
            # 3. Inject engagement tracking JavaScript (optional)
            engagement_script = f"""
<script>
(function() {{
    // Track engagement metrics
    var trackingId = '{tracking_id}';
    var startTime = Date.now();
    var maxScroll = 0;
    var actions = {{}};
    
    // Track scroll depth
    function trackScroll() {{
        var scrollPercent = Math.round((window.scrollY / (document.body.scrollHeight - window.innerHeight)) * 100);
        maxScroll = Math.max(maxScroll, scrollPercent);
    }}
    
    // Track copy events
    document.addEventListener('copy', function() {{
        actions.copied_text = true;
    }});
    
    // Track right-click
    document.addEventListener('contextmenu', function() {{
        actions.right_clicked = true;
    }});
    
    // Send engagement data on page unload
    function sendEngagementData() {{
        var timeSpent = Math.round((Date.now() - startTime) / 1000);
        var data = {{
            time_spent_seconds: timeSpent,
            scroll_percentage: maxScroll,
            actions: actions
        }};
        
        if (navigator.sendBeacon) {{
            navigator.sendBeacon('{base_url}/track/engagement/{tracking_id}/', JSON.stringify(data));
        }}
    }}
    
    // Event listeners
    window.addEventListener('scroll', trackScroll);
    window.addEventListener('beforeunload', sendEngagementData);
    
    // Send data every 30 seconds for active sessions
    setInterval(sendEngagementData, 30000);
}})();
</script>"""
            
            # Inject engagement script before closing head tag
            if '</head>' in html_content:
                html_content = html_content.replace('</head>', f'{engagement_script}</head>')
            
            logger.info(f"✅ Tracking injected for {tracking_id}")
            return html_content
            
        except Exception as e:
            logger.error(f"❌ Error injecting tracking: {e}")
            return html_content  # Return original content if tracking fails