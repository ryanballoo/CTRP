from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from utils.jwt_auth import CustomJWTAuthentication
from database.models.mongoConnection import db
from datetime import datetime

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_notifications(request):
    """Get notifications for current user"""
    try:
        # Get user info from request.user - handle both field names
        user_id = getattr(request.user, 'userID', None) or getattr(request.user, 'user_id', None)
        org_id = getattr(request.user, 'organizationID', None)
        user_role = getattr(request.user, 'role', None)
        
        print(f"🔔 API Debug: userID={user_id}, orgID={org_id}, role={user_role}")
        print(f"🔔 API Debug: request.user attributes: {dir(request.user)}")
        
        if not user_id:
            return Response({"success": False, "error": "User ID not found"}, status=400)
        
        notifications = list(db["notifications"].find(
            {"userID": user_id, "organizationID": org_id},
            {"_id": 0}
        ).sort("timestamp", -1).limit(50))
        
        print(f"🔔 API Debug: Found {len(notifications)} notifications")
        
        return Response({
            "success": True,
            "notifications": notifications,
            "unread_count": len([n for n in notifications if not n.get("read", False)])
        })
    except Exception as e:
        return Response({"success": False, "error": str(e)}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def mark_notification_read(request, notification_id):
    """Mark notification as read"""
    try:
        user_id = (request.user.get('user_id') or request.user.get('userID')) if hasattr(request.user, 'get') else (getattr(request.user, 'user_id', None) or getattr(request.user, 'userID', None))
        org_id = request.user.get('organizationID') if hasattr(request.user, 'get') else getattr(request.user, 'organizationID', None)
        
        result = db["notifications"].update_one(
            {
                "notificationID": notification_id,
                "userID": user_id,
                "organizationID": org_id
            },
            {"$set": {"read": True, "readAt": datetime.utcnow()}}
        )
        
        return Response({
            "success": True,
            "updated": result.modified_count > 0
        })
    except Exception as e:
        return Response({"success": False, "error": str(e)}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def mark_all_read(request):
    """Mark all notifications as read"""
    try:
        user_id = (request.user.get('user_id') or request.user.get('userID')) if hasattr(request.user, 'get') else (getattr(request.user, 'user_id', None) or getattr(request.user, 'userID', None))
        org_id = request.user.get('organizationID') if hasattr(request.user, 'get') else getattr(request.user, 'organizationID', None)
        
        result = db["notifications"].update_many(
            {"userID": user_id, "organizationID": org_id, "read": False},
            {"$set": {"read": True, "readAt": datetime.utcnow()}}
        )
        
        return Response({
            "success": True,
            "updated": result.modified_count
        })
    except Exception as e:
        return Response({"success": False, "error": str(e)}, status=500)

@api_view(['DELETE'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def delete_notification(request, notification_id):
    """Delete specific notification"""
    try:
        user_id = (request.user.get('user_id') or request.user.get('userID')) if hasattr(request.user, 'get') else (getattr(request.user, 'user_id', None) or getattr(request.user, 'userID', None))
        org_id = request.user.get('organizationID') if hasattr(request.user, 'get') else getattr(request.user, 'organizationID', None)
        
        result = db["notifications"].delete_one({
            "notificationID": notification_id,
            "userID": user_id,
            "organizationID": org_id,
            "priority": {"$ne": "HIGH"},
            "type": {"$nin": ["ALERT", "WARNING"]}
        })
        
        return Response({
            "success": True,
            "deleted": result.deleted_count > 0
        })
    except Exception as e:
        return Response({"success": False, "error": str(e)}, status=500)

@api_view(['DELETE'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def delete_all_notifications(request):
    """Delete all notifications for current user"""
    try:
        user_id = (request.user.get('user_id') or request.user.get('userID')) if hasattr(request.user, 'get') else (getattr(request.user, 'user_id', None) or getattr(request.user, 'userID', None))
        org_id = request.user.get('organizationID') if hasattr(request.user, 'get') else getattr(request.user, 'organizationID', None)
        
        result = db["notifications"].delete_many({
            "userID": user_id,
            "organizationID": org_id,
            "priority": {"$ne": "HIGH"},
            "type": {"$nin": ["ALERT", "WARNING"]}
        })
        
        return Response({
            "success": True,
            "deleted": result.deleted_count
        })
    except Exception as e:
        return Response({"success": False, "error": str(e)}, status=500)