from rest_framework.decorators import api_view
from rest_framework.response import Response
from database.models.mongoConnection import db

@api_view(['GET'])
def get_simple_analytics(request):
    """Get basic analytics data without role restrictions"""
    try:
        # Get all analytics records
        analytics_list = list(db["user_analytics"].find({}))
        
        if not analytics_list:
            return Response({
                "total_records": 0,
                "summary": {
                    "total_sessions": 0,
                    "total_users": 0,
                    "avg_sessions": 0,
                    "avg_click_rate": 0
                },
                "analytics": []
            })
        
        # Calculate summary
        total_sessions = sum(a.get('total_sessions', 0) for a in analytics_list)
        total_users = len(analytics_list)
        avg_sessions = total_sessions / total_users if total_users > 0 else 0
        avg_click_rate = sum(a.get('click_through_rate', 0) for a in analytics_list) / total_users if total_users > 0 else 0
        
        # Clean up analytics data
        for analytics in analytics_list:
            if '_id' in analytics:
                del analytics['_id']
        
        return Response({
            "total_records": total_users,
            "summary": {
                "total_sessions": total_sessions,
                "total_users": total_users,
                "avg_sessions": round(avg_sessions, 1),
                "avg_click_rate": round(avg_click_rate, 1)
            },
            "analytics": analytics_list
        })
        
    except Exception as e:
        return Response({"error": str(e)}, status=500)