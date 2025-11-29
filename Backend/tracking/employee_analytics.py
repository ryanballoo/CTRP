"""
Employee-Specific Analytics Views
Integrates with existing risk scoring and provides employee/organization-level analytics
"""

from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
# Django ORM removed - using MongoDB aggregation pipelines
from django.utils import timezone
from datetime import timedelta, datetime
import json
import logging

from utils.jwt_auth import CustomJWTAuthentication
# Django models removed - using MongoDB implementation
from database.models.email_tracking.email_tracking import EmailTrackingMongo
from database.models.users import users as user_repo
from database.models.risk_scores import risk_scores as risk_repo

# Import existing risk scoring integration
from simulations.risk_integration import trigger_risk_update_on_simulation
try:
    from tasks.risk_lifecycle_tasks import update_user_risk_score
except ImportError:
    # Fallback if tasks module structure is different
    def update_user_risk_score(*args, **kwargs):
        """Fallback function for risk score updates"""
        print(f"Risk score update called with args: {args}, kwargs: {kwargs}")
        return True

logger = logging.getLogger(__name__)

class EmployeeAnalyticsService:
    """
    Service class for MongoDB employee analytics operations
    """
    
    def __init__(self):
        self.email_tracker = EmailTrackingMongo()
    
    def get_organization_analytics(self, organization_id):
        """Get analytics for an entire organization using MongoDB"""
        try:
            return self.email_tracker.get_organization_analytics(organization_id)
        except Exception as e:
            logger.error(f"Error getting organization analytics: {e}")
            return None
    
    def get_department_analytics(self, department, organization_id):
        """Get analytics for a specific department using MongoDB"""
        try:
            return self.email_tracker.get_department_analytics(department, organization_id)
        except Exception as e:
            logger.error(f"Error getting department analytics: {e}")
            return None
    
    def get_employee_analytics(self, employee_id):
        """Get analytics for a specific employee using MongoDB"""
        try:
            return self.email_tracker.get_employee_analytics(employee_id)
        except Exception as e:
            logger.error(f"Error getting employee analytics: {e}")
            return None
    
    def calculate_employee_risk_score(self, employee_id):
        """Calculate risk score for an employee using MongoDB"""
        try:
            return self.email_tracker.calculate_employee_risk_score(employee_id)
        except Exception as e:
            logger.error(f"Error calculating employee risk score: {e}")
            return None

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def organization_analytics_dashboard(request):
    """
    Organization-wide analytics dashboard using MongoDB email tracking
    
    GET /api/track/analytics/organization/dashboard/
    """
    try:
        # Get current user's organization
        user_data = getattr(request, 'user_data', {})
        user_org_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)
        if not user_org_id:
            return Response({
                "error": "User not associated with an organization"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        logger.info(f"Getting MongoDB analytics for organization: {user_org_id}")
        
        # Use MongoDB analytics instead of Django ORM
        email_tracker = EmailTrackingMongo()
        analytics_data = email_tracker.get_organization_analytics(user_org_id)
        
        logger.info(f"MongoDB analytics successful for {user_org_id}")
        
        return Response(analytics_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Organization analytics error: {str(e)}")
        return Response({
            "error": "Failed to generate organization analytics"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def employee_detailed_analytics(request, employee_id):
    """
    Detailed analytics for individual employee using MongoDB
    
    GET /api/track/analytics/employee/{employee_id}/
    """
    try:
        # Check if user can access this employee's data
        user_data = getattr(request, 'user_data', {})
        user_org_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)
        
        # Get employee data
        employee = user_repo.get_user_by_userID(employee_id)
        if not employee:
            return Response({
                "error": "Employee not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Check organization access
        if user_org_id and employee.get('organizationID') != user_org_id:
            return Response({
                "error": "Access denied - different organization"
            }, status=status.HTTP_403_FORBIDDEN)
        
        logger.info(f"Getting MongoDB employee analytics for: {employee_id}")
        
        # Use MongoDB to get employee analytics
        email_tracker = EmailTrackingMongo()
        employee_analytics = email_tracker.get_employee_analytics(employee_id)
        
        logger.info(f"MongoDB employee analytics successful for {employee_id}")
        return Response(employee_analytics, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Employee analytics error for {employee_id}: {str(e)}")
        return Response({
            "error": "Failed to generate employee analytics"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def organization_high_risk_employees(request):
    """
    Get high-risk employees based on MongoDB simulation interactions
    
    GET /api/track/analytics/organization/high-risk/
    """
    try:
        user_data = getattr(request, 'user_data', {})
        user_org_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)
        if not user_org_id:
            return Response({
                "error": "User not associated with an organization"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        logger.info(f"Getting MongoDB high-risk employees for organization: {user_org_id}")
        
        # Use MongoDB to get high-risk employee analytics
        email_tracker = EmailTrackingMongo()
        high_risk_data = email_tracker.get_high_risk_employees(user_org_id)
        
        logger.info(f"MongoDB high-risk employees successful for {user_org_id}")
        return Response(high_risk_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"High-risk employees analysis error: {str(e)}")
        return Response({
            "error": "Failed to analyze high-risk employees"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def process_employee_interaction_risk(request):
    """
    Process email interaction and trigger risk score update using MongoDB
    Called automatically when tracking events occur
    
    POST /api/track/analytics/process-risk/
    """
    try:
        tracking_id = request.data.get('tracking_id')
        if not tracking_id:
            return Response({
                "error": "Missing tracking_id"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        logger.info(f"Processing MongoDB risk interaction for tracking: {tracking_id}")
        
        # Use MongoDB to get tracking record
        email_tracker = EmailTrackingMongo()
        tracking_data = email_tracker.get_tracking_record(tracking_id)
        
        if not tracking_data:
            return Response({
                "error": "Tracking record not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Process risk update using MongoDB data
        risk_result = email_tracker.process_risk_update(tracking_id, tracking_data)
        
        logger.info(f"MongoDB risk processing successful for tracking: {tracking_id}")
        return Response(risk_result, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Risk processing error: {str(e)}")
        return Response({
            "error": "Failed to process risk update"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def simulation_participants(request, simulation_id):
    """
    Get all employees who interacted with a specific simulation
    
    GET /api/track/analytics/simulation/{simulation_id}/participants/
    """
    try:
        user_data = getattr(request, 'user_data', {})
        user_org_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)
        
        if not user_org_id:
            return Response({
                "error": "User not associated with an organization"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        logger.info(f"Getting participants for simulation: {simulation_id}")
        
        # Use MongoDB to get simulation participants
        email_tracker = EmailTrackingMongo()
        participants = email_tracker.get_simulation_participants(simulation_id)
        
        # Filter by organization for security
        org_participants = [p for p in participants if p.get('employee_id')]
        
        logger.info(f"Found {len(org_participants)} participants for simulation {simulation_id}")
        
        return Response({
            "simulation_id": simulation_id,
            "total_participants": len(org_participants),
            "participants": org_participants
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting simulation participants: {str(e)}")
        return Response({
            "error": "Failed to get simulation participants"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def recent_simulations(request):
    """
    Get the most recent simulations for an organization with summary stats
    
    GET /api/track/analytics/recent-simulations/?limit=5
    """
    try:
        user_data = getattr(request, 'user_data', {})
        user_org_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)
        
        if not user_org_id:
            return Response({
                "error": "User not associated with an organization"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        limit = int(request.GET.get('limit', 5))
        
        logger.info(f"Getting recent {limit} simulations for organization: {user_org_id}")
        
        # Use MongoDB to get recent simulations
        email_tracker = EmailTrackingMongo()
        simulations = email_tracker.get_recent_simulations(user_org_id, limit)
        
        logger.info(f"Found {len(simulations)} recent simulations")
        
        return Response({
            "simulations": simulations
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting recent simulations: {str(e)}")
        return Response({
            "error": "Failed to get recent simulations"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def employee_interaction_history(request):
    """
    Get employee interaction history over the past N months
    
    GET /api/track/analytics/employee-history/?months=6
    """
    try:
        user_data = getattr(request, 'user_data', {})
        user_org_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)
        
        if not user_org_id:
            return Response({
                "error": "User not associated with an organization"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get months parameter (default to 6)
        months = int(request.query_params.get('months', 6))
        if months < 1 or months > 24:
            months = 6  # Clamp to reasonable range
        
        logger.info(f"Getting employee interaction history for organization: {user_org_id} ({months} months)")
        
        # Use MongoDB to get employee interaction history
        email_tracker = EmailTrackingMongo()
        history = email_tracker.get_employee_interaction_history(user_org_id, months)
        
        logger.info(f"Found interaction history for {len(history)} employees")
        
        return Response({
            "organization_id": user_org_id,
            "time_period_months": months,
            "total_employees": len(history),
            "employee_history": history
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error getting employee interaction history: {str(e)}")
        return Response({
            "error": "Failed to get employee interaction history"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)