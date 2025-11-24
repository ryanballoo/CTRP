from django.http import JsonResponse
from database.models.mongoConnection import db

def simple_user_analytics(request):
    """Simple analytics endpoint without any middleware for testing"""
    try:
        # Get all analytics records
        analytics = list(db["user_analytics"].find({}))
        
        # Remove MongoDB _id for JSON serialization
        for record in analytics:
            if '_id' in record:
                del record['_id']
        
        return JsonResponse({
            "success": True,
            "count": len(analytics),
            "data": analytics
        })
        
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=500)