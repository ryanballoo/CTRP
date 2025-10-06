"""
NLP Utilities
============

Utility functions for email cleaning, formatting, and post-processing
"""

import re
import logging
from typing import Dict, List, Optional
import hashlib
from datetime import datetime

logger = logging.getLogger(__name__)

class EmailCleaner:
    """Clean and format generated emails"""
    
    def __init__(self):
        self.forbidden_domains = [
            'gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com',
            'apple.com', 'microsoft.com', 'google.com', 'amazon.com'
        ]
        self.safe_domains = [
            'example.com', 'test-company.com', 'secure-portal.net',
            'business-update.org', 'notification-center.info'
        ]
    
    def clean_email_content(self, email_dict: Dict) -> Dict:
        """Clean and sanitize email content"""
        
        cleaned = {
            'subject': self._clean_subject(email_dict.get('subject', '')),
            'body': self._clean_body(email_dict.get('body', '')),
            'metadata': email_dict.get('metadata', {})
        }
        
        # Add safety markers
        cleaned['safety_markers'] = self._add_safety_markers(cleaned)
        
        return cleaned
    
    def _clean_subject(self, subject: str) -> str:
        """Clean email subject line"""
        
        # Remove model artifacts
        subject = re.sub(r'^(Subject:|Email:|Generate)', '', subject, flags=re.IGNORECASE)
        subject = subject.strip()
        
        # Ensure reasonable length
        if len(subject) > 100:
            subject = subject[:97] + "..."
        
        # Add urgency markers for realism (but safe)
        urgency_markers = ['[URGENT]', '[ACTION REQUIRED]', '[TIME SENSITIVE]']
        if not any(marker in subject.upper() for marker in urgency_markers):
            if 'urgent' in subject.lower() or 'immediate' in subject.lower():
                subject = f"[ACTION REQUIRED] {subject}"
        
        return subject
    
    def _clean_body(self, body: str) -> str:
        """Clean email body content"""
        
        # Remove model artifacts
        body = re.sub(r'^(Body:|Email:|Generate.*?:)', '', body, flags=re.IGNORECASE)
        
        # Replace real domains with safe ones
        for domain in self.forbidden_domains:
            body = re.sub(rf'\b{re.escape(domain)}\b', 'example.com', body, flags=re.IGNORECASE)
        
        # Replace real URLs with safe placeholders
        body = re.sub(r'https?://[^\s]+', '[SIMULATION-LINK]', body)
        
        # Clean up formatting
        body = re.sub(r'\n\s*\n\s*\n', '\n\n', body)  # Remove excessive newlines
        body = body.strip()
        
        # Ensure it ends with a call-to-action if missing
        if not self._has_call_to_action(body):
            body += "\n\nPlease click the link below to proceed:\n[SIMULATION-LINK]"
        
        return body
    
    def _has_call_to_action(self, body: str) -> bool:
        """Check if email has a call-to-action"""
        cta_patterns = [
            r'click.*link', r'download.*attachment', r'verify.*account',
            r'update.*information', r'confirm.*details', r'review.*document'
        ]
        
        return any(re.search(pattern, body, re.IGNORECASE) for pattern in cta_patterns)
    
    def _add_safety_markers(self, email_dict: Dict) -> Dict:
        """Add safety and tracking markers"""
        
        return {
            'simulation_id': self._generate_simulation_id(email_dict),
            'safety_notice': 'This is a cybersecurity training simulation',
            'tracking_enabled': True,
            'safe_links_only': True,
            'generated_timestamp': datetime.utcnow().isoformat()
        }
    
    def _generate_simulation_id(self, email_dict: Dict) -> str:
        """Generate unique simulation ID"""
        content = f"{email_dict['subject']}{email_dict['body']}{datetime.utcnow().isoformat()}"
        return hashlib.md5(content.encode()).hexdigest()[:12]
    
    def validate_email_safety(self, email_dict: Dict) -> Dict:
        """Validate email safety for deployment"""
        
        issues = []
        warnings = []
        
        subject = email_dict.get('subject', '')
        body = email_dict.get('body', '')
        
        # Check for forbidden content
        if any(domain in body.lower() for domain in self.forbidden_domains):
            issues.append("Contains real company domains")
        
        # Check for real URLs
        if re.search(r'https?://(?!example\.com)', body):
            issues.append("Contains real URLs")
        
        # Check for excessive urgency
        urgency_count = len(re.findall(r'urgent|immediate|asap|emergency', 
                                     f"{subject} {body}", re.IGNORECASE))
        if urgency_count > 3:
            warnings.append("High urgency language detected")
        
        # Check length
        if len(body) > 500:
            warnings.append("Email body is quite long")
        
        # Check for call-to-action
        if not self._has_call_to_action(body):
            warnings.append("No clear call-to-action detected")
        
        return {
            'is_safe': len(issues) == 0,
            'issues': issues,
            'warnings': warnings,
            'safety_score': max(0, 1.0 - (len(issues) * 0.3) - (len(warnings) * 0.1))
        }
    
    def format_for_deployment(self, email_dict: Dict, target_users: List[str]) -> Dict:
        """Format email for actual deployment"""
        
        cleaned_email = self.clean_email_content(email_dict)
        safety_check = self.validate_email_safety(cleaned_email)
        
        if not safety_check['is_safe']:
            raise ValueError(f"Email failed safety check: {safety_check['issues']}")
        
        # Personalize for deployment
        deployment_ready = {
            'subject': cleaned_email['subject'],
            'body': self._personalize_body(cleaned_email['body']),
            'target_users': target_users,
            'simulation_id': cleaned_email['safety_markers']['simulation_id'],
            'deployment_timestamp': datetime.utcnow().isoformat(),
            'safety_validated': True,
            'tracking_links': self._generate_tracking_links(target_users),
            'metadata': cleaned_email['metadata']
        }
        
        return deployment_ready
    
    def _personalize_body(self, body: str) -> str:
        """Add personalization placeholders"""
        
        # Replace generic greetings with personalization
        body = re.sub(r'Dear (Team|User|Employee)', 'Dear {user_name}', body, flags=re.IGNORECASE)
        body = re.sub(r'Hello (Team|User|Employee)', 'Hello {user_name}', body, flags=re.IGNORECASE)
        
        # Add department-specific placeholders
        body = body.replace('[DEPARTMENT]', '{department}')
        body = body.replace('[USER]', '{user_name}')
        
        return body
    
    def _generate_tracking_links(self, target_users: List[str]) -> Dict:
        """Generate tracking links for each user"""
        
        tracking_links = {}
        for user in target_users:
            user_hash = hashlib.md5(f"{user}{datetime.utcnow()}".encode()).hexdigest()[:8]
            tracking_links[user] = f"https://cybernest-sim.example.com/track/{user_hash}"
        
        return tracking_links

class EmailTemplates:
    """Predefined email templates for fallback"""
    
    @staticmethod
    def get_department_template(department: str, difficulty: str) -> Dict:
        """Get department-specific template"""
        
        templates = {
            'Finance': {
                'BEGINNER': {
                    'subject': 'Urgent: Invoce Review Needed (ASAP)',  # Intentional typo
                    'body': '''Dear Finance Team,
                    
We have recieved an invoice that needs your immedate attention. Please review the attached document and confirm payment processing.

Click here to review: [SIMULATION-LINK]

This must be completed today or we will face penalties.

Best regards,
Accounts Payable Team'''
                },
                'ADVANCED': {
                    'subject': 'Invoice Verification Required - Vendor Payment Processing',
                    'body': '''Dear Finance Team,

We have received an invoice from one of our verified vendors that requires your approval before processing payment. The invoice amount exceeds our standard approval threshold and needs departmental sign-off.

Please review the invoice details and approve payment processing through our secure portal:
[SIMULATION-LINK]

The payment deadline is approaching, and we want to maintain our vendor relationships by processing this on time.

Best regards,
Accounts Payable Department'''
                }
            }
        }
        
        return templates.get(department, {}).get(difficulty, {
            'subject': 'Action Required',
            'body': 'Please review and take necessary action. Click here: [SIMULATION-LINK]'
        })

# Global instances
email_cleaner = EmailCleaner()
email_templates = EmailTemplates()