"""
Tracking Services for Email Analytics
Provides utility functions for tracking and analytics
"""

import re
import requests
from datetime import datetime, timedelta
from django.db.models import Count, Avg, Q, F
from django.utils import timezone
# from .models import EmailTracking, EmailOpen, EmailClick, EmailEngagement  # Migrated to MongoDB
# All tracking models removed - using MongoDB implementation only
import logging

class TrackingService:
    @staticmethod
    def create_tracking_record(simulation_id, user_data, email_data, organization_id=None, employee_id=None):
        """
        Create a tracking record in MongoDB for a sent email
        Args:
            simulation_id: Simulation ID string
            user_data: dict with user info (email, user_id, id, name)
            email_data: dict with email info (subject, template_type, sender_profile)
            organization_id: Organization ID for notifications (optional)
            employee_id: Employee ID for risk scoring (optional)
        Returns:
            dict with tracking_id and inserted record fields, or None on failure
        """
        try:
            from pymongo import MongoClient
            import uuid
            from django.conf import settings
            client = MongoClient(settings.MONGO_CONNECTION_STRING)
            db = client[settings.MONGO_DATABASE_NAME]
            tracking_id = str(uuid.uuid4())
            record = {
                '_id': tracking_id,
                'simulation_id': simulation_id,
                'email_address': user_data.get('email', ''),
                'user_id': user_data.get('user_id', user_data.get('id', '')),
                'employee_id': employee_id or user_data.get('user_id', user_data.get('id', '')),
                'organization_id': organization_id,
                'name': user_data.get('name', ''),
                'subject': email_data.get('subject', ''),
                'template_type': email_data.get('template_type', ''),
                'sender_profile': email_data.get('sender_profile', ''),
                'sent_at': datetime.utcnow(),
                'is_opened': False,
                'open_count': 0,
                'is_clicked': False,
                'click_count': 0,
                'first_opened_at': None,
                'last_opened_at': None,
                'first_clicked_at': None,
                'last_clicked_at': None,
                'total_read_time_seconds': 0,
                'events': [],
                'click_events': [],
                'engagement_events': [],
            }
            db.email_tracking_enhanced.insert_one(record)
            record['tracking_id'] = tracking_id
            return record
        except Exception as e:
            logging.error(f"Failed to create tracking record: {e}")
            return None
    # ...existing code...
    @staticmethod
    def get_simulation_stats(simulation_id):
        # ...existing code...
        # Build MongoDB query from filters
        query = {}

    @staticmethod
    def _get_hourly_activity(emails):
        hourly_data = {hour: {'opens': 0, 'clicks': 0} for hour in range(24)}
        for email in emails:
            hour = email.get('sent_at', None)
            if hour is not None and isinstance(hour, datetime):
                hour = hour.hour
            elif hour is not None:
                try:
                    hour = datetime.fromisoformat(hour).hour
                except Exception:
                    continue
            else:
                continue
            if email.get('is_opened', False):
                hourly_data[hour]['opens'] += 1
            if email.get('is_clicked', False):
                hourly_data[hour]['clicks'] += 1
        return hourly_data
    
    @staticmethod
    def _get_daily_activity(emails):
        """Get daily breakdown of activity"""
        from collections import defaultdict
        daily_data = defaultdict(lambda: {'sends': 0, 'opens': 0, 'clicks': 0})
        
        for email in emails:
            date = email.sent_at.date().isoformat()
            daily_data[date]['sends'] += 1
            if email.is_opened:
                daily_data[date]['opens'] += 1
            if email.is_clicked:
                daily_data[date]['clicks'] += 1
        
        return dict(daily_data)
    
    @staticmethod
    def _get_engagement_funnel(emails):
        """Get engagement funnel metrics"""
        total = emails.count()
        opened = emails.filter(is_opened=True).count()
        clicked = emails.filter(is_clicked=True).count()
        engaged = emails.filter(total_read_time_seconds__gt=30).count()  # 30+ seconds = engaged
        
        return {
            'sent': total,
            'opened': opened,
            'clicked': clicked,
            'engaged': engaged,
            'open_rate': (opened / total) * 100 if total > 0 else 0,
            'click_rate': (clicked / total) * 100 if total > 0 else 0,
            'engagement_rate': (engaged / total) * 100 if total > 0 else 0
        }

def get_client_info(user_agent):
    """
    Parse user agent string to extract client information
    Args:
        user_agent: HTTP User-Agent string
    Returns:
        dict with parsed client info
    """
    if not user_agent:
        return {}
    
    # Email client detection patterns
    email_clients = {
        'Gmail': r'Gmail|googlemail',
        'Outlook': r'Outlook|Microsoft Office|OWA',
        'Apple Mail': r'Apple Mail|Mail/',
        'Thunderbird': r'Thunderbird',
        'Yahoo Mail': r'Yahoo|YahooMail',
        'AOL': r'AOL',
        'Webmail': r'webmail',
    }
    
    # Browser detection
    browsers = {
        'Chrome': r'Chrome',
        'Firefox': r'Firefox',
        'Safari': r'Safari(?!.*Chrome)',
        'Edge': r'Edge|Edg/',
        'Internet Explorer': r'MSIE|Trident',
        'Opera': r'Opera|OPR/'
    }
    
    # Device detection
    devices = {
        'mobile': r'Mobile|Android|iPhone|iPad|iPod|BlackBerry|IEMobile',
        'tablet': r'iPad|Tablet|PlayBook',
        'desktop': r'Windows|Macintosh|Linux|X11'
    }
    
    # OS detection
    operating_systems = {
        'Windows': r'Windows NT',
        'macOS': r'Macintosh|Mac OS X',
        'iOS': r'iPhone|iPad|iPod',
        'Android': r'Android',
        'Linux': r'Linux|X11'
    }
    
    result = {}
    
    # Detect email client
    for client, pattern in email_clients.items():
        if re.search(pattern, user_agent, re.IGNORECASE):
            result['email_client'] = client
            break
    
    # Detect browser
    for browser, pattern in browsers.items():
        if re.search(pattern, user_agent, re.IGNORECASE):
            result['browser'] = browser
            break
    
    # Detect device type
    for device_type, pattern in devices.items():
        if re.search(pattern, user_agent, re.IGNORECASE):
            result['device_type'] = device_type
            break
    
    # Detect OS
    for os_name, pattern in operating_systems.items():
        if re.search(pattern, user_agent, re.IGNORECASE):
            result['os'] = os_name
            break
    
    return result

def get_location_from_ip(ip_address):
    """
    Get location information from IP address
    Using a free IP geolocation service
    Args:
        ip_address: IP address string
    Returns:
        dict with location info
    """
    if not ip_address or ip_address in ['127.0.0.1', 'localhost', '::1']:
        return {'country': 'Local', 'city': 'Local', 'timezone': 'UTC'}
    
    try:
        # Using ipapi.co service (free tier: 1000 requests/day)
        response = requests.get(f'https://ipapi.co/{ip_address}/json/', timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                'country': data.get('country_name', ''),
                'city': data.get('city', ''),
                'timezone': data.get('timezone', ''),
                'region': data.get('region', ''),
                'latitude': data.get('latitude'),
                'longitude': data.get('longitude')
            }
    except Exception as e:
        # Could not get location for IP
        return {'country': 'Unknown', 'city': 'Unknown', 'timezone': 'UTC'}

def generate_tracking_urls(tracking_id, base_url='http://localhost:8000'):
    """
    Generate tracking URLs for email injection
    Args:
        tracking_id: UUID tracking ID
        base_url: Base URL for tracking endpoints
    Returns:
        dict with tracking URLs
    """
    return {
        'open_tracking_url': f"{base_url}/track/open/{tracking_id}/",
        'click_tracking_base': f"{base_url}/track/click/{tracking_id}/",
        'engagement_tracking_url': f"{base_url}/track/engagement/{tracking_id}/"
    }

def wrap_links_with_tracking(html_content, tracking_id, base_url='http://localhost:8000'):
    """
    Wrap all links in HTML content with tracking URLs
    Args:
        html_content: Original HTML content
        tracking_id: UUID tracking ID
        base_url: Base URL for tracking
    Returns:
        HTML content with tracking URLs
    """
    import re
    from urllib.parse import quote
    import base64
    
    click_base = f"{base_url}/track/click/{tracking_id}/"
    
    def replace_link(match):
        original_url = match.group(1)
        link_text = match.group(2) if len(match.groups()) > 1 else ''
        
        # Skip placeholder links that shouldn't be tracked
        placeholder_links = ['#', 'javascript:void(0)', 'javascript:', '', 'mailto:#']
        if original_url.strip() in placeholder_links:
            # Return original link without tracking
            return f'<a href="{original_url}">{link_text}</a>'
        
        # Only track real URLs (http/https/mailto with actual content)
        if not original_url.startswith(('http://', 'https://', 'mailto:')) or original_url in ['mailto:', 'mailto:#']:
            # Return original link without tracking for non-trackable URLs
            return f'<a href="{original_url}">{link_text}</a>'
        
        # Encode original URL for tracking
        encoded_url = base64.b64encode(original_url.encode()).decode()
        
        # Create tracking URL
        tracking_url = f"{click_base}?url={encoded_url}&link_text={quote(link_text[:100])}"
        
        return f'<a href="{tracking_url}">{link_text}</a>'
    
    # Replace all <a> tags
    pattern = r'<a\s+href=["\']([^"\']+)["\'][^>]*>([^<]*)</a>'
    tracked_content = re.sub(pattern, replace_link, html_content)
    
    return tracked_content