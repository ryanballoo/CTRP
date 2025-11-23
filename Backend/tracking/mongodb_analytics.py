# Backend/tracking/mongodb_analytics.py
"""
MongoDB-based Analytics Views
Replaces Django model-based analytics with pure MongoDB implementation
"""

from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
import logging

from utils.jwt_auth import CustomJWTAuthentication
from database.models.email_tracking.email_tracking import email_tracking_mongo
from database.models.users import users as user_repo

logger = logging.getLogger(__name__)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def organization_analytics_dashboard_mongodb(request):
    """
    MongoDB-based organization analytics dashboard
    Replaces the Django + MongoDB hybrid approach with pure MongoDB queries
    
    GET /api/track/analytics/organization/dashboard-mongodb/
    """
    try:
        # Get current user's organization
        user_org_id = getattr(request.user, 'organizationID', None)
        if not user_org_id:
            return Response({
                "error": "User not associated with an organization"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        logger.info(f"Getting MongoDB analytics for organization: {user_org_id}")
        
        # Get analytics data from MongoDB using aggregation pipeline
        analytics_data = email_tracking_mongo.get_organization_analytics(user_org_id)
        
        # Get high-risk interactions
        high_risk_interactions = email_tracking_mongo.get_high_risk_interactions(user_org_id, limit=10)
        
        # Add high-risk interactions to response
        analytics_data["high_risk_interactions"] = high_risk_interactions
        
        logger.info(f"MongoDB analytics successful - {analytics_data.get('email_campaign_stats', {}).get('total_emails_sent', 0)} emails analyzed")
        
        return Response(analytics_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"MongoDB analytics error: {str(e)}")
        return Response({
            "error": "Failed to generate organization analytics",
            "details": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def employee_detailed_analytics_mongodb(request, employee_id):
    """
    MongoDB-based detailed analytics for individual employee
    
    GET /api/track/analytics/employee-mongodb/{employee_id}/
    """
    try:
        # Check if user can access this employee's data
        user_org_id = getattr(request.user, 'organizationID', None)
        
        # Get employee data from MongoDB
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
        
        # Get employee's tracking records from MongoDB
        pipeline = [
            {"$match": {"employee.id": employee_id}},
            {"$sort": {"email_metadata.sent_at": -1}},
            {"$project": {
                "tracking_id": 1,
                "simulation_id": 1,
                "email_metadata": 1,
                "analytics": 1,
                "events": 1,
                "risk_data": 1
            }}
        ]
        
        employee_records = list(email_tracking_mongo.collection.aggregate(pipeline))
        
        # Calculate employee metrics
        total_emails = len(employee_records)
        opened_emails = sum(1 for r in employee_records if r["analytics"]["is_opened"])
        clicked_emails = sum(1 for r in employee_records if r["analytics"]["is_clicked"])
        
        # Calculate average response times
        open_times = [r["analytics"]["time_to_first_open_seconds"] 
                     for r in employee_records 
                     if r["analytics"]["time_to_first_open_seconds"] is not None]
        click_times = [r["analytics"]["time_to_first_click_seconds"] 
                      for r in employee_records 
                      if r["analytics"]["time_to_first_click_seconds"] is not None]
        
        avg_open_time = sum(open_times) / len(open_times) if open_times else 0
        avg_click_time = sum(click_times) / len(click_times) if click_times else 0
        
        # Risk assessment
        current_risk_score = employee.get('risk_score', 0)
        high_risk_count = sum(1 for r in employee_records if r["risk_data"]["should_trigger_risk_update"])
        
        employee_analytics = {
            "employee": {
                "id": employee_id,
                "name": f"{employee.get('firstName', '')} {employee.get('lastName', '')}".strip(),
                "email": employee.get('email', ''),
                "department": employee.get('department', ''),
                "job_title": employee.get('jobTitle', ''),
                "organization_id": employee.get('organizationID', ''),
                "current_risk_score": current_risk_score
            },
            "email_stats": {
                "total_emails_received": total_emails,
                "emails_opened": opened_emails,
                "emails_clicked": clicked_emails,
                "open_rate": round((opened_emails / total_emails * 100), 2) if total_emails > 0 else 0,
                "click_rate": round((clicked_emails / total_emails * 100), 2) if total_emails > 0 else 0,
                "average_open_time_seconds": round(avg_open_time, 2),
                "average_click_time_seconds": round(avg_click_time, 2)
            },
            "risk_assessment": {
                "current_risk_score": current_risk_score,
                "high_risk_interactions": high_risk_count,
                "risk_trend": "increasing" if high_risk_count > total_emails * 0.3 else "stable"
            },
            "recent_interactions": employee_records[:10],  # Last 10 interactions
            "generated_at": timezone.now().isoformat()
        }
        
        return Response(employee_analytics, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Employee analytics error: {str(e)}")
        return Response({
            "error": "Failed to generate employee analytics",
            "details": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def high_risk_employees_mongodb(request):
    """
    MongoDB-based high-risk employees analysis
    
    GET /api/track/analytics/organization/high-risk-employees-mongodb/
    """
    try:
        user_org_id = getattr(request.user, 'organizationID', None)
        if not user_org_id:
            return Response({
                "error": "User not associated with an organization"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        limit = int(request.GET.get('limit', 10))
        
        # MongoDB aggregation to find high-risk employees
        pipeline = [
            {"$match": {"employee.organization_id": user_org_id}},
            {
                "$group": {
                    "_id": "$employee.id",
                    "employee_name": {"$first": "$employee.name"},
                    "department": {"$first": "$employee.department"},
                    "total_emails": {"$sum": 1},
                    "clicked_emails": {"$sum": {"$cond": ["$analytics.is_clicked", 1, 0]}},
                    "high_risk_actions": {"$sum": {"$cond": ["$risk_data.should_trigger_risk_update", 1, 0]}},
                    "avg_click_time": {"$avg": "$analytics.time_to_first_click_seconds"},
                    "latest_interaction": {"$max": "$email_metadata.sent_at"}
                }
            },
            {
                "$project": {
                    "employee_id": "$_id",
                    "employee_name": 1,
                    "department": 1,
                    "total_emails": 1,
                    "clicked_emails": 1,
                    "high_risk_actions": 1,
                    "click_rate": {"$cond": [{"$gt": ["$total_emails", 0]}, {"$divide": ["$clicked_emails", "$total_emails"]}, 0]},
                    "avg_click_time_minutes": {"$cond": [{"$ne": ["$avg_click_time", None]}, {"$divide": ["$avg_click_time", 60]}, 0]},
                    "latest_interaction": 1,
                    "risk_score": {"$add": [
                        {"$multiply": ["$click_rate", 50]},  # Click rate weight
                        {"$cond": [{"$lt": ["$avg_click_time", 300]}, 30, 0]},  # Quick click penalty
                        {"$multiply": ["$high_risk_actions", 20]}  # High risk actions weight
                    ]}
                }
            },
            {"$match": {"click_rate": {"$gt": 0}}},  # Only employees who have clicked
            {"$sort": {"risk_score": -1}},
            {"$limit": limit}
        ]
        
        high_risk_results = list(email_tracking_mongo.collection.aggregate(pipeline))
        
        # Format for API response
        high_risk_employees = []
        for employee in high_risk_results:
            high_risk_employees.append({
                "employee_id": employee["employee_id"],
                "name": employee["employee_name"],
                "department": employee["department"],
                "email_stats": {
                    "total_emails": employee["total_emails"],
                    "clicked_emails": employee["clicked_emails"],
                    "click_rate": round(employee["click_rate"] * 100, 2),
                    "avg_click_time_minutes": round(employee["avg_click_time_minutes"], 2)
                },
                "risk_assessment": {
                    "risk_score": round(employee["risk_score"], 2),
                    "high_risk_actions": employee["high_risk_actions"],
                    "latest_interaction": employee["latest_interaction"].isoformat() if employee["latest_interaction"] else None
                }
            })
        
        return Response({
            "employees": high_risk_employees,
            "total_analyzed": len(high_risk_results),
            "organization_id": user_org_id,
            "generated_at": timezone.now().isoformat()
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"High-risk employees error: {str(e)}")
        return Response({
            "error": "Failed to analyze high-risk employees",
            "details": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_organization_analytics(request):
    """
    Simplified organization analytics endpoint for frontend compatibility
    """
    try:
        # Get organization_id from authenticated user or query params
        user_data = getattr(request, 'user_data', {})
        organization_id = user_data.get('organizationID') or request.GET.get('organization_id')
        
        if not organization_id:
            return JsonResponse({
                'error': 'Organization ID is required',
                'department_analytics': [],
                'total_emails_sent': 0
            }, status=400)
        
        print(f"📊 Getting MongoDB analytics for organization: {organization_id}")
        
        # Use MongoDB aggregation for analytics
        analytics_data = email_tracking_mongo.get_organization_analytics(organization_id)
        
        print(f"✅ MongoDB analytics retrieved successfully")
        
        return JsonResponse(analytics_data)
        
    except Exception as e:
        print(f"❌ Error getting MongoDB analytics: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'error': f'Failed to get analytics: {str(e)}',
            'department_analytics': [],
            'total_emails_sent': 0
        }, status=500)


@api_view(['GET'])
def get_analytics_health_check(request):
    """
    Health check endpoint for MongoDB analytics system
    """
    try:
        from database.models.mongoConnection import get_db
        db = get_db()
        
        if db is None:
            return JsonResponse({
                'status': 'error',
                'database': 'mongodb', 
                'error': 'Database connection failed'
            }, status=500)
        
        # Test database connection
        collection_count = len(db.list_collection_names())
        
        # Get basic stats
        email_tracking_count = db.email_tracking.count_documents({})
        
        return JsonResponse({
            'status': 'healthy',
            'database': 'mongodb',
            'collections_available': collection_count,
            'email_tracking_records': email_tracking_count,
            'migration_complete': True,
            'timestamp': timezone.now().isoformat()
        })
        
    except Exception as e:
        return JsonResponse({
            'status': 'error', 
            'error': str(e),
            'database': 'mongodb'
        }, status=500)