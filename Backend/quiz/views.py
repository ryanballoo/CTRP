from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
from database.models.mongoConnection import db
from middleware.auth_middleware.auth_middleware import CustomJWTAuthentication
from rest_framework.permissions import IsAuthenticated
from database.models.training_metrics.training_metrics import update_quiz_result

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def submit_quiz_result(request):
    """Submit quiz result and update user metrics"""
    try:
        user_id = getattr(request.user, 'userID', None) or getattr(request.user, 'user_id', None)
        org_id = getattr(request.user, 'organizationID', None)
        
        if not user_id:
            return Response({'error': 'User ID not found'}, status=400)
        
        # Get quiz data from request
        quiz_id = request.data.get('quizId')
        module_id = request.data.get('moduleId')
        score = request.data.get('score', 0)
        total_questions = request.data.get('totalQuestions', 0)
        completion_time = request.data.get('completionTime', 0)  # in seconds
        answers = request.data.get('answers', [])
        
        print(f"🎯 Quiz submission: user={user_id}, quiz={quiz_id}, score={score}/{total_questions}")
        
        if not quiz_id or not module_id:
            return Response({'error': 'quizId and moduleId are required'}, status=400)
        
        # Determine if quiz passed (assuming 70% is passing)
        passing_score = 0.7
        passed = (score / total_questions) >= passing_score if total_questions > 0 else False
        
        # Create quiz result record
        quiz_result = {
            "resultID": f"QUIZ-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user_id}",
            "userID": user_id,
            "organizationID": org_id,
            "quizId": quiz_id,
            "moduleId": module_id,
            "score": score,
            "totalQuestions": total_questions,
            "percentage": round((score / total_questions) * 100, 2) if total_questions > 0 else 0,
            "passed": passed,
            "completionTime": completion_time,
            "answers": answers,
            "submittedAt": datetime.utcnow()
        }
        
        # Save quiz result
        result = db["quiz_results"].insert_one(quiz_result)
        print(f"✅ Saved quiz result: {result.inserted_id}")
        
        # Update training metrics
        update_quiz_result(user_id, org_id, passed, completion_time)
        print(f"✅ Updated training metrics for user {user_id}")
        
        # If quiz passed, mark training assignment as completed
        if passed:
            db["training_assignments"].update_one(
                {"userID": user_id, "moduleId": module_id, "status": "ASSIGNED"},
                {"$set": {"status": "COMPLETED", "completedAt": datetime.utcnow()}}
            )
            print(f"✅ Marked training assignment as completed for user {user_id}")
        
        return Response({
            'success': True,
            'passed': passed,
            'score': score,
            'totalQuestions': total_questions,
            'percentage': quiz_result['percentage'],
            'message': 'Quiz completed successfully!' if passed else 'Quiz failed. You can retake it.'
        })
        
    except Exception as e:
        print(f"❌ Error submitting quiz result: {e}")
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_quiz_results(request):
    """Get quiz results for current user"""
    try:
        user_id = getattr(request.user, 'userID', None) or getattr(request.user, 'user_id', None)
        
        if not user_id:
            return Response({'error': 'User ID not found'}, status=400)
        
        # Get quiz results for user
        results = list(db["quiz_results"].find(
            {"userID": user_id},
            {"_id": 0}
        ).sort("submittedAt", -1))
        
        return Response({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_user_training_stats(request):
    """Get training statistics for current user"""
    try:
        user_id = getattr(request.user, 'userID', None) or getattr(request.user, 'user_id', None)
        
        if not user_id:
            return Response({'error': 'User ID not found'}, status=400)
        
        # Get user from database to get current metrics
        user = db["users"].find_one({"userID": user_id})
        if not user:
            return Response({'error': 'User not found'}, status=404)
        
        # Get training assignments
        assignments = list(db["training_assignments"].find(
            {"userID": user_id},
            {"_id": 0}
        ).sort("assignedAt", -1))
        
        # Get quiz results
        quiz_results = list(db["quiz_results"].find(
            {"userID": user_id},
            {"_id": 0}
        ).sort("submittedAt", -1))
        
        # Calculate stats
        total_assignments = len(assignments)
        completed_assignments = len([a for a in assignments if a.get("status") == "COMPLETED"])
        missed_assignments = len([a for a in assignments if a.get("status") == "MISSED"])
        
        stats = {
            "totalAssignments": total_assignments,
            "completedAssignments": completed_assignments,
            "missedAssignments": missed_assignments,
            "completionRate": round((completed_assignments / total_assignments) * 100, 2) if total_assignments > 0 else 0,
            "totalQuizAttempts": len(quiz_results),
            "passedQuizzes": user.get("no_of_quizzes_passed", 0),
            "failedQuizzes": user.get("no_of_failed_quizzes", 0),
            "avgCompletionTime": round(sum([r.get("completionTime", 0) for r in quiz_results]) / len(quiz_results), 2) if quiz_results else 0,
            "daysSinceLastTraining": user.get("days_since_training", 0),
            "clickThroughRate": user.get("click_through_rate", 0),
            "recentAssignments": assignments[:5],
            "recentQuizResults": quiz_results[:5]
        }
        
        return Response({
            'success': True,
            'stats': stats
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)