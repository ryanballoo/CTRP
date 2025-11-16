from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from datetime import datetime
from database.models.mongoConnection import db
from middleware.auth_middleware.auth_middleware import CustomJWTAuthentication
from rest_framework.permissions import IsAuthenticated
from .tasks import create_training_notification
from database.models.training_metrics.training_metrics import update_training_assigned

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def assign_training(request):
    """Assign training module to users"""
    try:
        user_ids = request.data.get('userIds', [])
        module_id = request.data.get('moduleId')
        module_title = request.data.get('moduleTitle')
        due_date = request.data.get('dueDate')
        
        print(f"🎓 Training Assignment Request: userIds={user_ids}, moduleId={module_id}, title={module_title}")
        
        if not user_ids or not module_id:
            return Response({'error': 'userIds and moduleId are required'}, status=400)
        
        # Get admin info
        admin_id = getattr(request.user, 'userID', None) or getattr(request.user, 'user_id', None)
        print(f"🎓 Admin ID: {admin_id}")
        
        # Create training assignments
        assignments_created = 0
        for user_id in user_ids:
            print(f"🎓 Processing user: {user_id}")
            
            # Get user details - try by userID first, then by name
            user = db["users"].find_one({"userID": user_id})
            if not user:
                # Try to find by name if userID lookup failed
                name_parts = user_id.split(' ')
                if len(name_parts) >= 2:
                    user = db["users"].find_one({
                        "firstName": {"$regex": name_parts[0], "$options": "i"},
                        "lastName": {"$regex": name_parts[1], "$options": "i"}
                    })
                    if user:
                        user_id = user.get('userID')  # Update to actual userID
                        print(f"🔄 Found user by name: {user_id}")
            
            if not user:
                print(f"❌ User {user_id} not found")
                continue
                
            user_name = f"{user.get('firstName', '')} {user.get('lastName', '')}".strip()
            if not user_name:
                user_name = user.get('email', user_id).split('@')[0]
            
            user_org_id = user.get('organizationID')
            print(f"🎓 User {user_name} - OrgID: {user_org_id}")
            
            # Create training assignment
            assignment = {
                "assignmentID": f"TRAIN-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user_id}",
                "userID": user_id,
                "moduleId": module_id,
                "moduleTitle": module_title,
                "assignedBy": admin_id,
                "assignedAt": datetime.utcnow(),
                "dueDate": datetime.fromisoformat(due_date.replace('Z', '+00:00')) if due_date else None,
                "status": "ASSIGNED",
                "organizationID": user_org_id
            }
            result1 = db["training_assignments"].insert_one(assignment)
            print(f"✅ Created assignment: {result1.inserted_id}")
            
            # Create notification directly
            notification = {
                "notificationID": f"TRAINING-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user_id}",
                "userID": user_id,
                "organizationID": user_org_id,
                "type": "TRAINING",
                "title": "New Training Assignment",
                "message": f"You have been assigned: {module_title}",
                "timestamp": datetime.utcnow(),
                "read": False,
                "priority": "MEDIUM",
                "metadata": {
                    "moduleId": module_id,
                    "moduleTitle": module_title,
                    "assignmentID": assignment["assignmentID"],
                    "assignedBy": admin_id
                }
            }
            result2 = db["notifications"].insert_one(notification)
            print(f"✅ Created notification: {result2.inserted_id}")
            
            # Update training metrics
            update_training_assigned(user_id, user_org_id)
            print(f"✅ Updated training metrics for user {user_id}")
            
            assignments_created += 1
        
        # Create admin confirmation notification
        admin_user = db["users"].find_one({"userID": admin_id})
        admin_org_id = admin_user.get('organizationID') if admin_user else None
        
        admin_notification = {
            "notificationID": f"ADMIN-TRAINING-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{admin_id}",
            "userID": admin_id,
            "organizationID": admin_org_id,
            "type": "INFO",
            "title": "Training Assignment Completed",
            "message": f"Successfully assigned '{module_title}' to {assignments_created} users",
            "timestamp": datetime.utcnow(),
            "read": False,
            "priority": "LOW",
            "metadata": {
                "moduleId": module_id,
                "moduleTitle": module_title,
                "assignedCount": assignments_created,
                "action": "training_assignment"
            }
        }
        db["notifications"].insert_one(admin_notification)
        
        return Response({
            'success': True,
            'message': f'Training assigned to {assignments_created} users'
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_training_modules(request):
    """Get available training modules"""
    modules = [
        {"id": 1, "title": "Cybersecurity Basics", "duration": 10, "difficulty": "Beginner"},
        {"id": 2, "title": "Phishing Awareness", "duration": 7, "difficulty": "Beginner"},
        {"id": 3, "title": "Incident Response", "duration": 15, "difficulty": "Intermediate"},
        {"id": 4, "title": "Is this email phishing or legitimate?", "duration": 15, "difficulty": "Beginner"},
        {"id": 5, "title": "Social Engineering Awareness", "duration": 8, "difficulty": "Intermediate"},
        {"id": 6, "title": "Password Security & Authentication", "duration": 10, "difficulty": "Intermediate"}
    ]
    
    return Response({'modules': modules})

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_user_assignments(request):
    """Get training assignments for current user"""
    try:
        user_id = getattr(request.user, 'userID', None) or getattr(request.user, 'user_id', None)
        assignments = list(db["training_assignments"].find(
            {"userID": user_id},
            {"_id": 0}
        ).sort("assignedAt", -1))
        
        return Response({'assignments': assignments})
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)