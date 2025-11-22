from django.utils.deprecation import MiddlewareMixin
from database.models.user_analytics import user_analytics as analytics_repo
import logging
import time

logger = logging.getLogger(__name__)

class AnalyticsMiddleware(MiddlewareMixin):
    """Middleware to track user page visits and session duration"""
    
    def process_request(self, request):
        # Record request start time for session duration tracking
        request._analytics_start_time = time.time()
        return None
    
    def process_response(self, request, response):
        # Only track for authenticated users
        if hasattr(request, 'user') and hasattr(request.user, 'user_id'):
            try:
                user_id = getattr(request.user, 'user_id', None)
                organization_id = getattr(request.user, 'organizationID', None)
                
                if user_id and organization_id:
                    # Track page visit for API endpoints
                    if request.path.startswith('/api/') and request.method == 'GET':
                        analytics_repo.update_page_visit(user_id, organization_id, request.path)
                    
                    # Auto-track session duration for every request
                    if hasattr(request, '_analytics_start_time'):
                        duration_seconds = time.time() - request._analytics_start_time
                        duration_minutes = duration_seconds / 60
                        # Track all requests to build up session time
                        analytics_repo.update_session_duration(user_id, organization_id, duration_minutes)
                            
            except Exception as e:
                logger.warning(f"Analytics middleware error: {e}")
        
        return response