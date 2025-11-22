from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime, timedelta
from database.models.mongoConnection import db
from middleware.auth_middleware.auth_middleware import CustomJWTAuthentication
from rest_framework.permissions import IsAuthenticated
from database.models.training_metrics.training_metrics import update_quiz_result

# Import training modules to get quiz data
from training.views import TRAINING_MODULES

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def submit_quiz_result(request):
    """Submit quiz result and update user metrics"""
    print(f"🚀 QUIZ API CALLED - Data: {request.data}")
    try:
        # Get user ID
        user_id = None
        for attr in ['user_id', 'userID', 'id', 'pk', 'email']:
            if hasattr(request.user, attr):
                value = getattr(request.user, attr)
                if attr in ['user_id', 'userID', 'id'] and value:
                    user_id = value
        
        if not user_id:
            user_id = getattr(request.user, 'email', None)
            if not user_id:
                return Response({'error': 'User ID not found'}, status=400)
        
        # Get user from database
        print(f"🔍 Looking for user with userID: {user_id}")
        user = db["users"].find_one({"userID": user_id})
        print(f"🔍 User found by userID: {user is not None}")
        if not user:
            print(f"🔍 Trying to find user by email: {user_id}")
            user = db["users"].find_one({"email": user_id})
            if user:
                user_id = user.get('userID')
                print(f"🔍 Found user by email, actual userID: {user_id}")
        
        if not user:
            print(f"❌ User not found in database with userID or email: {user_id}")
            return Response({'error': 'User not found in database'}, status=404)
        
        print(f"✅ User found: {user.get('email', 'no email')}, userID: {user_id}")
        
        org_id = user.get('organizationID')
        print(f"🔍 User org_id: {org_id}")
        
        # Get quiz data from request
        module_id = request.data.get('moduleId')
        user_answers = request.data.get('answers', [])  # User's answers
        completion_time = request.data.get('completionTime', 0)
        
        if not module_id:
            return Response({'error': 'moduleId is required'}, status=400)
        
        # Get the actual quiz data from training modules
        module = next((m for m in TRAINING_MODULES if m['id'] == int(module_id)), None)
        if not module or 'quiz' not in module:
            return Response({'error': 'Module or quiz not found'}, status=404)
        
        quiz_questions = module['quiz']['questions']
        module_title = module['title']
        
        # Calculate score based on actual quiz data
        score = 0
        detailed_answers = []
        
        for i, question in enumerate(quiz_questions):
            user_answer = user_answers[i] if i < len(user_answers) else None
            
            is_correct = False
            user_answer_text = 'No answer'
            
            if question.get('type') == 'fill-blank':
                # Handle fill-in-the-blank questions
                correct_answer = question['correctAnswer']
                if user_answer is not None:
                    user_answer_text = str(user_answer)
                    # Case-insensitive comparison for fill-blank
                    is_correct = user_answer_text.lower().strip() == correct_answer.lower().strip()
            else:
                # Handle multiple choice questions
                correct_answer_index = question['correctAnswer']
                correct_answer = question['options'][correct_answer_index] if question['options'] else str(correct_answer_index)
                
                if user_answer is not None:
                    if isinstance(user_answer, int):
                        is_correct = user_answer == correct_answer_index
                        user_answer_text = question['options'][user_answer] if user_answer < len(question['options']) else 'Invalid'
                    else:
                        user_answer_text = str(user_answer)
                        is_correct = user_answer_text == correct_answer
            
            if is_correct:
                score += 1
            
            detailed_answers.append({
                'questionId': question['id'],
                'question': question['question'],
                'userAnswer': user_answer_text,
                'correctAnswer': question['correctAnswer'] if question.get('type') == 'fill-blank' else correct_answer,
                'isCorrect': is_correct,
                'explanation': question.get('explanation', '')
            })
        
        total_questions = len(quiz_questions)
        percentage = round((score / total_questions) * 100, 2) if total_questions > 0 else 0
        passed = percentage >= 70  # 70% passing grade
        print(f"🔍 Quiz result: score={score}/{total_questions}, percentage={percentage}%, passed={passed}")
        
        # Create quiz result record
        quiz_result = {
            "resultID": f"QUIZ-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{user_id}",
            "userID": user_id,
            "organizationID": org_id,
            "quizId": f"module-{module_id}-quiz",
            "moduleId": str(module_id),
            "moduleTitle": module_title,
            "score": score,
            "totalQuestions": total_questions,
            "percentage": percentage,
            "passed": passed,
            "completionTime": completion_time,
            "time_taken": completion_time,  # Add this field for analytics
            "answers": detailed_answers,
            "questions": quiz_questions,
            "submittedAt": datetime.utcnow()
        }
        
        # Also save to quiz_responses collection for analytics
        quiz_response = {
            "userID": user_id,
            "organizationID": org_id,
            "quiz_id": f"module-{module_id}-quiz",
            "module_id": str(module_id),
            "time_taken": completion_time,  # Time in seconds
            "score": score,
            "total_questions": total_questions,
            "percentage": percentage,
            "passed": passed,
            "submitted_at": datetime.utcnow()
        }
        db["quiz_responses"].insert_one(quiz_response)
        
        # Save quiz result
        result = db["quiz_results"].insert_one(quiz_result)
        print(f"✅ Quiz saved with ID: {result.inserted_id}")
        print(f"✅ Quiz response saved for analytics with time_taken: {completion_time} seconds")
        
        # Update analytics with quiz metrics
        try:
            from database.models.user_analytics import user_analytics as analytics_repo
            analytics_repo.update_quiz_metrics(user_id, org_id)
        except Exception as analytics_error:
            print(f"⚠️ Failed to update quiz analytics for {user_id}: {analytics_error}")
        
        # Update training metrics
        print(f"🔍 About to update user quiz statistics for user: {user_id}")
        update_quiz_result(user_id, org_id, passed, completion_time)
        
        # Determine if this is the first attempt for this module (exclude current submission)
        try:
            existing_attempts = db["quiz_results"].count_documents({
                "userID": user_id,
                "moduleId": str(module_id),
                "_id": {"$ne": result.inserted_id}
            })
        except Exception:
            existing_attempts = 0

        # If this is the first attempt (no previous records), persist a module completion
        if existing_attempts == 0:
            try:
                module_completion = {
                    "userID": user_id,
                    "organizationID": org_id,
                    "moduleId": str(module_id),
                    "moduleTitle": module_title,
                    "firstAttemptPassed": bool(passed),
                    "completedAt": datetime.utcnow()
                }

                # Use upsert to avoid duplicates if another process inserted concurrently
                db["module_completions"].update_one(
                    {"userID": user_id, "moduleId": str(module_id)},
                    {"$setOnInsert": module_completion},
                    upsert=True
                )

                # Mark training assignment as completed for assigned entries (first attempt counts)
                db["training_assignments"].update_one(
                    {"userID": user_id, "moduleId": str(module_id), "status": "ASSIGNED"},
                    {"$set": {"status": "COMPLETED", "completedAt": datetime.utcnow()}},
                    upsert=False
                )
                print(f"✅ Recorded module completion for user {user_id}, module {module_id}")
            except Exception as e:
                print(f"⚠️ Failed to record module completion: {e}")

        # Update user quiz statistics
        if passed:
            # Check if this is the first time passing this module (exclude current submission and recent passes)
            print(f"🔍 Checking for existing passed quizzes for user {user_id}, module {module_id}")
            two_minutes_ago = datetime.utcnow() - timedelta(minutes=2)
            existing_passed = db["quiz_results"].count_documents({
                "userID": user_id, 
                "moduleId": str(module_id), 
                "passed": True,
                "_id": {"$ne": result.inserted_id},  # Exclude the current quiz result
                "submittedAt": {"$lt": two_minutes_ago}  # Only count passes older than 2 minutes
            })
            print(f"🔍 Existing passed quizzes for this module (older than 2 mins): {existing_passed}")
            
            if existing_passed == 0:  # First time passing this module
                print(f"🔍 Attempting to increment quizzes passed for user: {user_id}")
                try:
                    # First try to increment
                    update_result = db["users"].update_one(
                        {"userID": user_id},
                        {"$inc": {"no_of_quizzes_passed": 1}}
                    )
                    print(f"🔍 Update result: matched={update_result.matched_count}, modified={update_result.modified_count}")
                    
                    if update_result.modified_count == 0:
                        # Field might not exist, create it
                        print(f"🔍 Field might not exist, setting to 1...")
                        db["users"].update_one(
                            {"userID": user_id},
                            {"$set": {"no_of_quizzes_passed": 1}}
                        )
                        print(f"✅ Set no_of_quizzes_passed to 1")
                    else:
                        print(f"✅ Incremented quizzes passed for user {user_id}")
                        
                except Exception as e:
                    import traceback
                    print(f"❌ Error updating quizzes passed: {e}")
                    print(f"❌ Full traceback: {traceback.format_exc()}")
                    # Fallback: just set the field to 1
                    try:
                        db["users"].update_one(
                            {"userID": user_id},
                            {"$set": {"no_of_quizzes_passed": 1}}
                        )
                        print(f"✅ Fallback: Set no_of_quizzes_passed to 1")
                    except Exception as fallback_error:
                        print(f"❌ Fallback also failed: {fallback_error}")
            
            # (Already handled marking assignment completed on first attempt)
        else:
            # Increment failed quizzes count
            print(f"🔍 Attempting to increment failed quizzes for user: {user_id}")
            try:
                update_result = db["users"].update_one(
                    {"userID": user_id},
                    {"$inc": {"no_of_failed_quizzes": 1}}
                )
                print(f"🔍 Update result: matched={update_result.matched_count}, modified={update_result.modified_count}")
                
                if update_result.modified_count == 0:
                    # Field might not exist, create it
                    print(f"🔍 Field might not exist, setting to 1...")
                    db["users"].update_one(
                        {"userID": user_id},
                        {"$set": {"no_of_failed_quizzes": 1}}
                    )
                    print(f"✅ Set no_of_failed_quizzes to 1")
                else:
                    print(f"✅ Incremented failed quizzes for user {user_id}")
                    
            except Exception as e:
                import traceback
                print(f"❌ Error updating failed quizzes: {e}")
                print(f"❌ Full traceback: {traceback.format_exc()}")
                # Fallback: just set the field to 1
                try:
                    db["users"].update_one(
                        {"userID": user_id},
                        {"$set": {"no_of_failed_quizzes": 1}}
                    )
                    print(f"✅ Fallback: Set no_of_failed_quizzes to 1")
                except Exception as fallback_error:
                    print(f"❌ Fallback also failed: {fallback_error}")
        
        return Response({
            'success': True,
            'passed': passed,
            'score': score,
            'totalQuestions': total_questions,
            'percentage': percentage,
            'message': 'Quiz completed successfully!' if passed else 'Quiz failed. You can retake it.'
        })
        
    except Exception as e:
        import traceback
        return Response({'error': str(e), 'traceback': traceback.format_exc()}, status=500)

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
        completed_assignments = len([a for a in assignments if a.get('status') == 'COMPLETED'])
        
        return Response({
            'success': True,
            'stats': {
                'totalAssignments': total_assignments,
                'completedAssignments': completed_assignments,
                'totalQuizzes': len(quiz_results),
                'averageScore': sum(qr.get('percentage', 0) for qr in quiz_results) / len(quiz_results) if quiz_results else 0
            },
            'assignments': assignments,
            'quizResults': quiz_results
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_quiz_questions(request, module_id):
    """Get quiz questions for a specific module"""
    try:
        # Get the module and its quiz questions
        module = next((m for m in TRAINING_MODULES if m['id'] == int(module_id)), None)
        if not module or 'quiz' not in module:
            return Response({'error': 'Module or quiz not found'}, status=404)
        
        return Response({
            'success': True,
            'moduleTitle': module['title'],
            'questions': module['quiz']['questions']
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['POST'])
def test_quiz_api(request):
    """Simple test endpoint"""
    print(f"🧪 TEST API CALLED: {request.data}")
    
    # Insert test record
    test_record = {
        "testID": f"TEST-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
        "data": request.data,
        "timestamp": datetime.utcnow()
    }
    
    result = db["quiz_results"].insert_one(test_record)
    print(f"💾 Test record saved: {result.inserted_id}")
    
    return Response({'success': True, 'inserted_id': str(result.inserted_id)})

@api_view(['GET'])
def debug_database(request):
    """Debug endpoint to check database records"""
    try:
        quiz_results_count = db["quiz_results"].count_documents({})
        lesson_completions_count = db["lesson_completions"].count_documents({})
        training_assignments_count = db["training_assignments"].count_documents({})
        
        # Get recent records
        recent_quiz_results = list(db["quiz_results"].find({}, {"_id": 0}).sort("submittedAt", -1).limit(5))
        recent_assignments = list(db["training_assignments"].find({}, {"_id": 0}).sort("assignedAt", -1).limit(5))
        
        return Response({
            'success': True,
            'database_records': {
                'quiz_results_count': quiz_results_count,
                'lesson_completions_count': lesson_completions_count,
                'training_assignments_count': training_assignments_count
            },
            'recent_data': {
                'quiz_results': recent_quiz_results,
                'assignments': recent_assignments
            }
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=500)