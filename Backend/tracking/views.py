from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.cache import never_cache
from django.utils import timezone
from django.db import transaction
from django.urls import reverse
import json
import base64
from io import BytesIO
from PIL import Image
import logging
import uuid
# Django models removed - using MongoDB implementation
from database.models.email_tracking.email_tracking import EmailTrackingMongo
from .services import TrackingService, get_client_info, get_location_from_ip

# Import employee analytics views
from .employee_analytics import (
    organization_analytics_dashboard,
    employee_detailed_analytics, 
    organization_high_risk_employees,
    process_employee_interaction_risk
)

logger = logging.getLogger(__name__)

# 1x1 transparent pixel for open tracking
TRACKING_PIXEL = base64.b64decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg=='
)

@never_cache
@csrf_exempt
def track_email_open(request, tracking_id):
    """
    Track email opens via 1x1 pixel image
    URL: /track/open/<tracking_id>/
    """
    try:
        logger.info(f"📧 TRACKING PIXEL REQUEST: tracking_id={tracking_id}")
        
        # Get email tracking record from MongoDB
        from pymongo import MongoClient
        from django.conf import settings
        from datetime import datetime
        
        client = MongoClient(settings.MONGO_CONNECTION_STRING)
        db = client[settings.MONGO_DATABASE_NAME]
        
        # Ensure tracking_id is a string for MongoDB query
        tracking_id_str = str(tracking_id)
        email_tracking = db.email_tracking_enhanced.find_one({'_id': tracking_id_str})
        
        if not email_tracking:
            logger.warning(f"❌ Tracking ID not found in MongoDB: {tracking_id_str}")
            return HttpResponse(TRACKING_PIXEL, content_type='image/png')
        
        logger.info(f"✅ Found tracking record for: {email_tracking.get('email_address', 'unknown')}")
        
        # Get client info
        ip_address = request.META.get('REMOTE_ADDR', '')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        client_info = get_client_info(user_agent)
        location = get_location_from_ip(ip_address) if ip_address else {}
        
        # Update main tracking record in MongoDB
        now = datetime.utcnow()
        update_fields = {
            'last_opened_at': now
        }
        
        if not email_tracking.get('is_opened', False):
            update_fields.update({
                'is_opened': True,
                'first_opened_at': now,
                'user_agent': user_agent,
                'device_type': client_info.get('device_type', ''),
                'browser': client_info.get('browser', ''),
                'email_client': client_info.get('email_client', ''),
                'operating_system': client_info.get('os', ''),
                'ip_address': ip_address,
                'country': location.get('country', ''),
                'city': location.get('city', ''),
                'timezone': location.get('timezone', '')
            })
        
        result = db.email_tracking_enhanced.update_one(
            {'_id': tracking_id_str},
            {'$set': update_fields, '$inc': {'open_count': 1}}
        )
        
        logger.info(f"📊 MongoDB update result: matched={result.matched_count}, modified={result.modified_count}")
        
        # Record open event in MongoDB
        EmailTrackingMongo.record_event(
            tracking_id,
            'open',
            {
                'ip_address': ip_address,
                'user_agent': user_agent,
                'country': location.get('country', ''),
                'city': location.get('city', ''),
                'email_client': client_info.get('email_client', ''),
                'device_type': client_info.get('device_type', '')
            }
        )
        
        logger.info(f"✅ Email open tracked successfully: {tracking_id} from {ip_address} ({location.get('city', 'unknown')})")
        
        # NEW: Trigger employee interaction alert for admin dashboard
        if email_tracking.get('employee_id') and email_tracking.get('organization_id'):
            try:
                from celery_tasks import process_employee_interaction_alert
                # Trigger async alert processing
                process_employee_interaction_alert.delay(
                    tracking_id=str(tracking_id),
                    interaction_type='email_opened'
                )
                logger.info(f"Employee interaction alert triggered for {email_tracking.get('employee_name', 'Unknown')}")
            except Exception as e:
                logger.error(f"Failed to trigger interaction alert: {str(e)}")
        
        # NEW: Automatically trigger risk update if employee data is available
        if email_tracking.get('employee_id') and not email_tracking.get('risk_score_updated', False):
            try:
                # Import risk processing functions directly to avoid DRF view complications
                from simulations.risk_integration import trigger_risk_update_on_simulation
                
                # Trigger async risk processing without going through DRF
                import threading
                def process_risk_async():
                    try:
                        trigger_risk_update_on_simulation(
                            user_id=email_tracking.get('user_id') or email_tracking.get('employee_id'),
                            simulation_id=email_tracking.get('simulation_id'),
                            interaction_type='email_open',
                            employee_id=email_tracking.get('employee_id'),
                            organization_id=email_tracking.get('organization_id')
                        )
                        # Mark as processed
                        db.email_tracking_enhanced.update_one(
                            {'_id': tracking_id_str},
                            {'$set': {'risk_score_updated': True}}
                        )
                        logger.info(f"Risk update completed for employee {email_tracking.get('employee_id')}")
                    except Exception as e:
                        logger.error(f"Risk update failed for employee {email_tracking.get('employee_id')}: {str(e)}")
                
                risk_thread = threading.Thread(target=process_risk_async)
                risk_thread.daemon = True  # Don't block server shutdown
                risk_thread.start()
                
                logger.info(f"Risk update triggered for employee {email_tracking.employee_id} on email open")
            except Exception as risk_error:
                logger.warning(f"Failed to trigger risk update for {tracking_id}: {str(risk_error)}")
        
        # Return 1x1 transparent pixel
        response = HttpResponse(TRACKING_PIXEL, content_type='image/png')
        response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response['Pragma'] = 'no-cache'
        response['Expires'] = '0'
        return response
        
    except Exception as e:
        logger.error(f"Error tracking email open {tracking_id}: {str(e)}")
        # Still return pixel even on error
        return HttpResponse(TRACKING_PIXEL, content_type='image/png')

@never_cache
@csrf_exempt
def track_email_click(request, tracking_id):
    """
    Track email clicks and redirect to original URL
    URL: /track/click/<tracking_id>/?url=<encoded_url>&link_text=<text>&position=<pos>
    """
    try:
        # Get email tracking record from MongoDB
        from pymongo import MongoClient
        from django.conf import settings
        from datetime import datetime
        
        client = MongoClient(settings.MONGO_CONNECTION_STRING)
        db = client[settings.MONGO_DATABASE_NAME]
        
        # Ensure tracking_id is a string for MongoDB query
        tracking_id_str = str(tracking_id)
        email_tracking = db.email_tracking_enhanced.find_one({'_id': tracking_id_str})
        
        if not email_tracking:
            logger.warning(f"Tracking ID not found: {tracking_id_str}")
            return JsonResponse({'error': 'Tracking ID not found'}, status=404)
        
        # Get click parameters
        original_url = request.GET.get('url', '')
        link_text = request.GET.get('link_text', '')
        position = request.GET.get('position', '')
        button_type = request.GET.get('button_type', '')
        
        if not original_url:
            return JsonResponse({'error': 'No URL provided'}, status=400)
        
        # Decode URL if it's base64 encoded
        try:
            original_url = base64.b64decode(original_url).decode('utf-8')
        except:
            pass  # URL might not be encoded
        
        # Handle invalid URLs (like #, javascript:, etc.)
        if not original_url or original_url in ['#', 'javascript:void(0)', 'javascript:', '']:
            logger.warning(f"Invalid or placeholder URL detected for tracking {tracking_id}: '{original_url}'")
            # Use a default safe URL or show a message page
            original_url = "https://www.google.com"  # Safe fallback URL
        
        # Validate URL format
        if not original_url.startswith(('http://', 'https://', 'mailto:')):
            logger.warning(f"Non-standard URL format for tracking {tracking_id}: '{original_url}'")
            # Add https:// if it looks like a domain
            if '.' in original_url and ' ' not in original_url:
                original_url = f"https://{original_url}"
            else:
                original_url = "https://www.google.com"
        
        # Get client info
        ip_address = request.META.get('REMOTE_ADDR', '')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        referrer = request.META.get('HTTP_REFERER', '')
        client_info = get_client_info(user_agent)
        location = get_location_from_ip(ip_address) if ip_address else {}
        
        # Update tracking record in MongoDB
        now = datetime.utcnow()
        update_fields = {
            'last_clicked_at': now
        }
        
        if not email_tracking.get('is_clicked', False):
            update_fields.update({
                'is_clicked': True,
                'first_clicked_at': now
            })
        
        # Create click event
        click_event = {
            'clicked_at': now,
            'original_url': original_url,
            'link_text': link_text,
            'link_position': position,
            'button_type': button_type,
            'ip_address': ip_address,
            'user_agent': user_agent,
            'referrer': referrer,
            'country': location.get('country', ''),
            'city': location.get('city', '')
        }
        
        # Update tracking record and add click event
        # Ensure tracking_id is a string for MongoDB
        tracking_id_str = str(tracking_id)
        
        # Also mark as opened if this is the first interaction (since pixel might be blocked)
        open_update = {}
        if not email_tracking.get('is_opened', False):
            logger.info(f"📧 First interaction - marking email as opened (pixel may have been blocked)")
            open_update = {
                'is_opened': True,
                'first_opened_at': now,
                'user_agent': user_agent,
                'device_type': client_info.get('device_type', ''),
                'browser': client_info.get('browser', ''),
                'operating_system': client_info.get('os', ''),
                'ip_address': ip_address,
                'country': location.get('country', ''),
                'city': location.get('city', '')
            }
        
        db.email_tracking_enhanced.update_one(
            {'_id': tracking_id_str},
            {
                '$set': {**update_fields, **open_update},
                '$inc': {'click_count': 1},
                '$push': {'click_events': click_event}
            }
        )
        
        logger.info(f"Email click tracked: {tracking_id} -> {original_url[:100]}")
        
        # NEW: Trigger employee interaction alert for admin dashboard (CRITICAL - click is high risk)
        if email_tracking.get('employee_id') and email_tracking.get('organization_id'):
            try:
                from celery_tasks import process_employee_interaction_alert
                # Trigger async alert processing for click (high priority)
                process_employee_interaction_alert.delay(
                    tracking_id=str(tracking_id),
                    interaction_type='email_clicked'
                )
                logger.info(f"CRITICAL: Employee click alert triggered for {email_tracking.get('employee_name', 'Unknown')}")
            except Exception as e:
                logger.error(f"Failed to trigger click alert: {str(e)}")
        
        # NEW: Automatically trigger risk update for clicks (high-priority)
        if email_tracking.get('employee_id') and not email_tracking.get('risk_score_updated', False):
            try:
                # Import risk processing functions directly
                from simulations.risk_integration import trigger_risk_update_on_simulation
                
                # Trigger async risk processing (clicks are always high-risk)
                import threading
                def process_click_risk_async():
                    try:
                        trigger_risk_update_on_simulation(
                            user_id=email_tracking.get('user_id') or email_tracking.get('employee_id'),
                            simulation_id=email_tracking.get('simulation_id'),
                            interaction_type='email_click',  # Higher risk than opens
                            employee_id=email_tracking.get('employee_id'),
                            organization_id=email_tracking.get('organization_id')
                        )
                        # Mark as processed
                        db.email_tracking_enhanced.update_one(
                            {'_id': tracking_id_str},
                            {'$set': {'risk_score_updated': True}}
                        )
                        logger.info(f"High-priority risk update completed for employee {email_tracking.get('employee_id')}")
                    except Exception as e:
                        logger.error(f"Risk update failed for employee {email_tracking.get('employee_id')}: {str(e)}")
                
                risk_thread = threading.Thread(target=process_click_risk_async)
                risk_thread.daemon = True  # Don't block server shutdown
                risk_thread.start()
                
                logger.info(f"High-priority risk update triggered for employee {email_tracking.get('employee_id')} on email click")
            except Exception as risk_error:
                logger.warning(f"Failed to trigger risk update for click {tracking_id}: {str(risk_error)}")
        
        # Redirect to original URL
        from django.shortcuts import redirect
        return redirect(original_url)
        
    except Exception as e:
        logger.error(f"Error tracking email click {tracking_id}: {str(e)}")
        return JsonResponse({'error': 'Tracking failed'}, status=500)

@csrf_exempt
def track_engagement(request, tracking_id):
    """
    Track detailed engagement metrics via JavaScript
    URL: /track/engagement/<tracking_id>/
    POST data: {time_spent, scroll_percentage, actions}
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        # Get email tracking record from MongoDB
        from pymongo import MongoClient
        from django.conf import settings
        from datetime import datetime
        
        tracking_id_str = str(tracking_id)
        client = MongoClient(settings.MONGO_CONNECTION_STRING)
        db = client[settings.MONGO_DATABASE_NAME]
        email_tracking = db.email_tracking_enhanced.find_one({'_id': tracking_id_str})
        
        if not email_tracking:
            return JsonResponse({'error': 'Tracking ID not found'}, status=404)
        
        # Parse engagement data
        data = json.loads(request.body)
        time_spent = data.get('time_spent_seconds', 0)
        scroll_percentage = data.get('scroll_percentage', 0)
        actions = data.get('actions', {})
        
        # Get client info
        ip_address = request.META.get('REMOTE_ADDR', '')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Update tracking record in MongoDB
        engagement_event = {
            'timestamp': datetime.utcnow(),
            'time_spent_seconds': time_spent,
            'scroll_percentage': scroll_percentage,
            'copied_text': actions.get('copied_text', False),
            'right_clicked': actions.get('right_clicked', False),
            'keyboard_shortcuts_used': actions.get('shortcuts', []),
            'ip_address': ip_address,
            'user_agent': user_agent
        }
        
        update_fields = {
            '$inc': {'total_read_time_seconds': time_spent},
            '$push': {'engagement_events': engagement_event}
        }
        
        if actions.get('copied_text'):
            update_fields['$set'] = {'is_forwarded': True}
        
        db.email_tracking_enhanced.update_one(
            {'_id': tracking_id_str},
            update_fields
        )
        
        logger.info(f"Engagement tracked: {tracking_id} - {time_spent}s, {scroll_percentage}% scroll")
        
        return JsonResponse({'status': 'success'})
        
    except Exception as e:
        logger.error(f"Error tracking engagement {tracking_id}: {str(e)}")
        return JsonResponse({'error': 'Tracking failed'}, status=500)

def get_tracking_stats(request, tracking_id=None):
    """
    Get tracking statistics for a specific email or simulation
    URL: /track/stats/<tracking_id>/  or  /track/stats/?simulation_id=<id>
    """
    try:
        if tracking_id:
            # Single email stats from MongoDB
            from pymongo import MongoClient
            from django.conf import settings
            
            tracking_id_str = str(tracking_id)
            client = MongoClient(settings.MONGO_CONNECTION_STRING)
            db = client[settings.MONGO_DATABASE_NAME]
            email_tracking = db.email_tracking_enhanced.find_one({'_id': tracking_id_str})
            
            if not email_tracking:
                return JsonResponse({'error': 'Tracking ID not found'}, status=404)
            
            stats = TrackingService.get_email_stats(email_tracking)
        else:
            # Simulation stats
            simulation_id = request.GET.get('simulation_id')
            if not simulation_id:
                return JsonResponse({'error': 'No tracking_id or simulation_id provided'}, status=400)
            
            stats = TrackingService.get_simulation_stats(simulation_id)
        
        return JsonResponse(stats)
        
    except Exception as e:
        logger.error(f"Error getting tracking stats: {str(e)}")
        return JsonResponse({'error': 'Failed to get stats'}, status=500)

def get_detailed_analytics(request):
    """
    Get detailed analytics with filters
    URL: /track/analytics/?simulation_id=<id>&start_date=<date>&end_date=<date>
    """
    try:
        filters = {
            'simulation_id': request.GET.get('simulation_id'),
            'start_date': request.GET.get('start_date'),
            'end_date': request.GET.get('end_date'),
            'template_type': request.GET.get('template_type'),
            'department': request.GET.get('department')
        }
        
        analytics = TrackingService.get_detailed_analytics(filters)
        return JsonResponse(analytics)
        
    except Exception as e:
        logger.error(f"Error getting detailed analytics: {str(e)}")
        return JsonResponse({'error': 'Failed to get analytics'}, status=500)

def email_preview(request, tracking_id):
    """
    Preview tracked email in browser (for testing)
    URL: /track/preview/<tracking_id>/
    """
    try:
        # Get email tracking record from MongoDB
        from pymongo import MongoClient
        from django.conf import settings
        
        tracking_id_str = str(tracking_id)
        client = MongoClient(settings.MONGO_CONNECTION_STRING)
        db = client[settings.MONGO_DATABASE_NAME]
        email_tracking = db.email_tracking_enhanced.find_one({'_id': tracking_id_str})
        
        if not email_tracking:
            return JsonResponse({'error': 'Tracking ID not found'}, status=404)
        
        # This would typically show the email content
        # For now, return basic info
        context = {
            'tracking_id': tracking_id,
            'email': email_tracking.get('email_address'),
            'sent_at': email_tracking.get('sent_at'),
            'template_type': email_tracking.get('template_type'),
            'open_count': email_tracking.get('open_count', 0),
            'click_count': email_tracking.get('click_count', 0)
        }
        
        return render(request, 'tracking/email_preview.html', context)
        
    except Exception as e:
        logger.error(f"Error previewing email {tracking_id}: {str(e)}")
        return JsonResponse({'error': 'Email not found'}, status=404)

def manual_tracking_open(request, tracking_id):
    """
    Manual endpoint to trigger an email open event for testing
    URL: /track/test-open/<tracking_id>/
    """
    try:
        from pymongo import MongoClient
        from django.conf import settings
        from datetime import datetime
        
        tracking_id_str = str(tracking_id)
        client = MongoClient(settings.MONGO_CONNECTION_STRING)
        db = client[settings.MONGO_DATABASE_NAME]
        email_tracking = db.email_tracking_enhanced.find_one({'_id': tracking_id_str})
        
        if not email_tracking:
            return JsonResponse({
                'success': False,
                'error': 'Tracking ID not found',
                'tracking_id': tracking_id_str
            }, status=404)
        
        # Update as opened
        now = datetime.utcnow()
        result = db.email_tracking_enhanced.update_one(
            {'_id': tracking_id_str},
            {
                '$set': {
                    'is_opened': True,
                    'first_opened_at': now if not email_tracking.get('is_opened') else email_tracking.get('first_opened_at'),
                    'last_opened_at': now
                },
                '$inc': {'open_count': 1}
            }
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Email marked as opened',
            'tracking_id': tracking_id_str,
            'email': email_tracking.get('email_address'),
            'matched': result.matched_count,
            'modified': result.modified_count,
            'open_count': email_tracking.get('open_count', 0) + 1
        })
        
    except Exception as e:
        logger.error(f"Error in test tracking open: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
def create_tracking_record(request):
    """
    Create a new tracking record from VPS
    URL: /track/create/
    Method: POST
    Expected headers: X-Auth-Token, X-VPS-Source
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        # Optional VPS authentication (for enhanced security, but not required for basic functionality)
        auth_token = request.headers.get('X-Auth-Token')
        vps_source = request.headers.get('X-VPS-Source')
        
        # Log for monitoring but don't block requests
        if not auth_token:
            logger.info("VPS tracking record creation without auth token (development mode)")
            # Continue processing - auth is optional for development
        
        # Parse JSON data
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
        
        # Validate required fields
        required_fields = ['tracking_id', 'simulation_id', 'email_address']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return JsonResponse({
                'error': 'Missing required fields',
                'missing_fields': missing_fields
            }, status=400)
        
        # Get employee data if provided
        employee_data = data.get('employee_data', {})
        
        # Create tracking record with enhanced employee data using MongoDB
        from pymongo import MongoClient
        from django.conf import settings
        from datetime import datetime
        
        client = MongoClient(settings.MONGO_CONNECTION_STRING)
        db = client[settings.MONGO_DATABASE_NAME]
        
        tracking_record = {
            '_id': data['tracking_id'],
            'tracking_id': data['tracking_id'],
            'simulation_id': data['simulation_id'],
            'user_id': data.get('user_id', ''),
            'email_address': data['email_address'],
            'subject': data.get('subject', ''),
            'template_type': data.get('template_type', 'corporate_urgent'),
            'sender_profile': data.get('sender_profile', 'corporate_generic'),
            'sent_at': datetime.utcnow(),
            
            # Employee-specific fields
            'employee_id': data.get('employee_id', ''),
            'organization_id': data.get('organization_id', ''),
            'employee_name': employee_data.get('name', f"{employee_data.get('first_name', '')} {employee_data.get('last_name', '')}").strip(),
            'employee_department': employee_data.get('department', ''),
            'employee_job_title': employee_data.get('job_title', ''),
            'employee_manager_email': employee_data.get('manager_email', ''),
            'initial_risk_score': employee_data.get('current_risk_score'),
            
            # Tracking fields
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
        }
        
        db.email_tracking_enhanced.insert_one(tracking_record)
        
        logger.info(f"VPS tracking record created: {tracking_record['tracking_id']} for {tracking_record['email_address']}")
        
        return JsonResponse({
            'success': True,
            'tracking_id': str(tracking_record['tracking_id']),
            'created_at': tracking_record['sent_at'].isoformat(),
            'message': 'Tracking record created successfully'
        }, status=201)
        
    except Exception as e:
        logger.error(f"Error creating VPS tracking record: {str(e)}")
        return JsonResponse({
            'error': 'Failed to create tracking record',
            'details': str(e)
        }, status=500)
