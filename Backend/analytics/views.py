from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication
from database.models.user_analytics import user_analytics as analytics_repo
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def track_login(request):
    """Track user login session"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        
        if not user_id or not organization_id:
            return Response({"error": "Missing user context"}, status=400)
        
        # Increment session count
        success = analytics_repo.increment_session_count(user_id, organization_id)
        
        if success:
            # Calculate weekly metrics
            analytics_repo.calculate_weekly_metrics(user_id, organization_id)
            return Response({"message": "Login tracked successfully"})
        else:
            return Response({"error": "Failed to track login"}, status=500)
            
    except Exception as e:
        logger.error(f"Error tracking login: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def track_page_visit(request):
    """Track page visits for click-through rate"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        
        page_path = request.data.get('page_path')
        
        if not all([user_id, organization_id, page_path]):
            return Response({"error": "Missing required data"}, status=400)
        
        success = analytics_repo.update_page_visit(user_id, organization_id, page_path)
        
        if success:
            return Response({"message": "Page visit tracked successfully"})
        else:
            return Response({"error": "Failed to track page visit"}, status=500)
            
    except Exception as e:
        logger.error(f"Error tracking page visit: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['POST'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def track_session_duration(request):
    """Track session duration"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        
        duration_minutes = request.data.get('duration_minutes', 0)
        
        if not user_id or not organization_id:
            return Response({"error": "Missing user context"}, status=400)
        
        success = analytics_repo.update_session_duration(user_id, organization_id, duration_minutes)
        
        if success:
            return Response({"message": "Session duration tracked successfully"})
        else:
            return Response({"error": "Failed to track session duration"}, status=500)
            
    except Exception as e:
        logger.error(f"Error tracking session duration: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_user_analytics(request):
    """Get analytics data for current user - accessible by employees for their own data"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id')
        organization_id = user_data.get('organizationID')
        user_role = user_data.get('role')
        
        # Allow employees to access their own analytics data
        if not user_id:
            return Response({"error": "Missing user context"}, status=400)
        
        # Update quiz metrics before returning data
        analytics_repo.update_quiz_metrics(user_id, organization_id)
        
        analytics = analytics_repo.get_analytics_by_user(user_id)
        
        if not analytics:
            # Return default analytics structure
            analytics = {
                "userID": user_id,
                "organizationID": organization_id,
                "total_sessions": 0,
                "login_consistency": 0,
                "click_through_rate": 0,
                "avg_sessions_per_week": 0,
                "avg_session_duration": 0,
                "avg_response_time": 0
            }
        
        # Remove MongoDB _id for JSON serialization
        if '_id' in analytics:
            del analytics['_id']
        
        return Response({
            "success": True,
            "data": [analytics]  # Wrap in array for compatibility
        })
        
    except Exception as e:
        logger.error(f"Error getting user analytics: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_organization_analytics(request):
    """Get real user analytics data for organization (admin only, excludes security admins)"""
    try:
        # Get user context from request
        user_data = getattr(request, 'user_ctx', {})
        user_role = user_data.get('role') or getattr(request.user, 'role', None)
        organization_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)
        
        # Debug logging
        logger.info(f"User context: {user_data}")
        logger.info(f"User role: {user_role}")
        logger.info(f"Request user: {request.user}")
        
        allowed_admin_roles = ['SECURITYADMIN', 'ADMIN', 'ORGADMIN']
        if user_role not in allowed_admin_roles:
            logger.error(f"Access denied - user role '{user_role}' not in {allowed_admin_roles}")
            return Response({"error": f"Insufficient permissions - role: {user_role}"}, status=403)
        
        if not organization_id:
            return Response({"error": "Missing organization context"}, status=400)
        
        # Get all users in organization, exclude security admins - LIMIT TO FIRST 50 FOR PERFORMANCE
        from database.models.users import users as user_repo
        all_users = user_repo.get_users_by_organization(organization_id)
        org_employees = [u for u in all_users if u.get('role') == 'EMPLOYEE'][:50]
        
        user_activities = []
        total_sessions = total_duration = total_response_time = 0
        active_count = 0
        
        # Total modules to use for progress calculation (business rule: 6 modules)
        total_quizzes_available = 6

        for user in org_employees:
            user_id = user['userID']
            
            # Get analytics from user_analytics collection
            analytics = analytics_repo.get_analytics_by_user(user_id)
            
            # Get most recent quiz result date
            from database.models.mongoConnection import db
            recent_quiz = db["quiz_results"].find_one(
                {"userID": user_id},
                sort=[("submittedAt", -1)]
            )
            last_quiz_date = recent_quiz.get("submittedAt") if recent_quiz else None

            # Count unique modules with PASSED quizzes only
            try:
                unique_modules_passed = len(db["quiz_results"].distinct("moduleId", {"userID": user_id, "passed": True}))
                quizzes_passed = unique_modules_passed
            except Exception:
                quizzes_passed = 0

            try:
                modules_completed = db["module_completions"].count_documents({"userID": user_id})
            except Exception:
                modules_completed = 0

            # Compute progress percent (business rule: percent = quizzes_passed / 6)
            progress_percent = 0
            if total_quizzes_available > 0:
                # Cap quizzes_passed at total_quizzes_available to avoid >100% display
                capped_passed = min(quizzes_passed, total_quizzes_available)
                progress_percent = round((capped_passed / total_quizzes_available) * 100, 1)
            
            # Debug logging
            logger.info(f"User {user_id}: analytics from collection = {analytics}")
            
            # Fallback to user document data if no analytics record
            if not analytics:
                analytics = {
                    'total_sessions': user.get('total_sessions', 0),
                    'avg_session_duration': user.get('avg_session_duration', 0),
                    'login_consistency': user.get('login_consistency', 0),
                    'click_through_rate': user.get('click_through_rate', 0),
                    'avg_response_time': user.get('avg_response_time', 0),
                    'avg_sessions_per_week': user.get('avg_sessions_per_week', 0),
                    'total_session_duration': user.get('total_session_duration', 0),
                    'last_login': user.get('lastLogin'),
                    'last_quiz_date': last_quiz_date,
                    'page_visits': user.get('page_visits', [])
                }
                logger.info(f"User {user_id}: using fallback data = {analytics}")
            else:
                # Add quiz date to existing analytics
                analytics['last_quiz_date'] = last_quiz_date
            
            # Build user activity record
            user_name = f"{user.get('firstName', '')} {user.get('lastName', '')}".strip() or user.get('email', '').split('@')[0]
            
            user_activity = {
                'userID': user_id,
                'userName': user_name,
                'department': user.get('department', 'Unknown'),
                'total_sessions': analytics.get('total_sessions', 0),
                'avg_session_duration': analytics.get('avg_session_duration', 0),
                'total_session_duration': analytics.get('total_session_duration', 0),
                'login_consistency': analytics.get('login_consistency', 0),
                'click_through_rate': analytics.get('click_through_rate', 0),
                'avg_response_time': analytics.get('avg_response_time', 0),
                'avg_sessions_per_week': analytics.get('avg_sessions_per_week', 0),
                'last_login': analytics.get('last_login') or user.get('lastLogin'),
                'last_quiz_date': analytics.get('last_quiz_date'),
                'quizzes_passed': quizzes_passed,
                'modules_completed': modules_completed,
                'total_quizzes': total_quizzes_available,
                'progress_percent': progress_percent,
                'page_visits': analytics.get('page_visits', [])
            }
            
            logger.info(f"Final user_activity for {user_id}: {user_activity}")
            
            user_activities.append(user_activity)
            
            # Aggregate for summary
            sessions = analytics.get('total_sessions', 0)
            duration = analytics.get('avg_session_duration', 0)
            response_time = analytics.get('avg_response_time', 0)
            
            total_sessions += sessions
            total_duration += duration
            total_response_time += response_time
            
            if sessions > 0:
                active_count += 1
        
        # Calculate organization summary
        total_employees = len(org_employees)
        avg_sessions = (total_sessions / total_employees) if total_employees > 0 else 0
        avg_duration = (total_duration / total_employees) if total_employees > 0 else 0
        avg_response_time = (total_response_time / total_employees) if total_employees > 0 else 0
        
        response_data = {
            "organization_summary": {
                "total_employees": total_employees,
                "active_users": active_count,
                "avg_total_sessions": round(avg_sessions, 1),
                "avg_session_duration": round(avg_duration, 1),
                "avg_quiz_response_time": round(avg_response_time, 1)
            },
            "user_activities": user_activities
        }
        
        logger.info(f"Final API response: {response_data}")
        return Response(response_data)
        
    except Exception as e:
        logger.error(f"Error getting organization analytics: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def debug_analytics_data(request):
    """Debug endpoint to check raw analytics data"""
    try:
        # Get user context from request
        user_data = getattr(request, 'user_ctx', {})
        user_role = user_data.get('role') or getattr(request.user, 'role', None)
        organization_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)
        
        allowed_admin_roles = ['SECURITYADMIN', 'ADMIN', 'ORGADMIN']
        if user_role not in allowed_admin_roles:
            return Response({"error": "Insufficient permissions"}, status=403)
        
        if not organization_id:
            return Response({"error": "Missing organization context"}, status=400)
        
        from database.models.users import users as user_repo
        all_users = user_repo.get_users_by_organization(organization_id)
        org_employees = [u for u in all_users if u.get('role') == 'EMPLOYEE']
        
        debug_data = []
        for user in org_employees[:3]:  # First 3 users for debugging
            user_id = user['userID']
            analytics = analytics_repo.get_analytics_by_user(user_id)
            
            debug_data.append({
                'userID': user_id,
                'userName': f"{user.get('firstName', '')} {user.get('lastName', '')}".strip(),
                'analytics_collection': analytics,
                'user_document_fields': {
                    'total_sessions': user.get('total_sessions'),
                    'avg_session_duration': user.get('avg_session_duration'),
                    'click_through_rate': user.get('click_through_rate'),
                    'lastLogin': user.get('lastLogin')
                }
            })
        
        # Also get raw analytics collection data
        from database.models.mongoConnection import db
        raw_analytics = list(db['user_analytics'].find({'organizationID': organization_id}))
        
        return Response({
            'organization_id': organization_id,
            'total_employees': len(org_employees),
            'debug_data': debug_data,
            'raw_analytics_count': len(raw_analytics),
            'sample_analytics': raw_analytics[:2] if raw_analytics else []
        })
        
    except Exception as e:
        logger.error(f"Error in debug endpoint: {e}")
        return Response({"error": str(e)}, status=500)


@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_module_performance(request):
    """Return per-module latest quiz performance for all users in org (admin-only)"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_role = user_data.get('role') or getattr(request.user, 'role', None)
        organization_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)

        allowed_admin_roles = ['SECURITYADMIN', 'ADMIN', 'ORGADMIN']
        if user_role not in allowed_admin_roles:
            return Response({"error": "Insufficient permissions"}, status=403)

        if not organization_id:
            return Response({"error": "Missing organization context"}, status=400)

        # Load modules
        try:
            from training.views import TRAINING_MODULES
        except Exception:
            TRAINING_MODULES = []

        # Get users in organization (employees only) - LIMIT TO FIRST 50 FOR PERFORMANCE
        from database.models.users import users as user_repo
        all_users = user_repo.get_users_by_organization(organization_id)
        org_employees = [u for u in all_users if u.get('role') == 'EMPLOYEE'][:50]

        from database.models.mongoConnection import db

        modules_out = []
        for module in TRAINING_MODULES:
            module_id = module.get('id')
            module_title = module.get('title')

            results = []
            for user in org_employees:
                user_id = user['userID']
                user_name = f"{user.get('firstName','')} {user.get('lastName','')}".strip() or user.get('email','').split('@')[0]

                # Best quiz result for this user+module (exclude null/zero percentages)
                latest = db["quiz_results"].find_one({"userID": user_id, "moduleId": str(module_id), "percentage": {"$ne": None, "$gt": 0}}, sort=[("percentage", -1)])

                # Module completion record if any
                completion = db["module_completions"].find_one({"userID": user_id, "moduleId": str(module_id)})

                latestQuiz = None
                if latest:
                    latestQuiz = {
                        'percentage': latest.get('percentage'),
                        'passed': latest.get('passed'),
                        'submittedAt': latest.get('submittedAt'),
                        'score': latest.get('score')
                    }

                results.append({
                    'userID': user_id,
                    'userName': user_name,
                    'department': user.get('department', 'Unknown'),
                    'latestQuiz': latestQuiz,
                    'completed': bool(completion),
                    'firstAttemptPassed': completion.get('firstAttemptPassed') if completion else None
                })

            modules_out.append({
                'moduleId': module_id,
                'moduleTitle': module_title,
                'results': results
            })

        return Response({
            'success': True,
            'modules': modules_out
        })

    except Exception as e:
        logger.error(f"Error getting module performance: {e}")
        return Response({"error": "Internal server error"}, status=500)


@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def get_my_module_performance(request):
    """Return per-module latest quiz performance for the current user (self view)"""
    try:
        # Resolve user id from request context
        user_data = getattr(request, 'user_ctx', {})
        user_id = user_data.get('user_id') or getattr(request.user, 'userID', None) or getattr(request.user, 'user_id', None)

        if not user_id:
            return Response({"error": "User ID not found"}, status=400)

        try:
            from training.views import TRAINING_MODULES
        except Exception:
            TRAINING_MODULES = []

        from database.models.mongoConnection import db

        modules_out = []
        for module in TRAINING_MODULES:
            module_id = module.get('id')
            module_title = module.get('title')

            latest = db["quiz_results"].find_one({"userID": user_id, "moduleId": str(module_id), "percentage": {"$ne": None, "$gt": 0}}, sort=[("percentage", -1)])
            completion = db["module_completions"].find_one({"userID": user_id, "moduleId": str(module_id)})

            latestQuiz = None
            if latest:
                latestQuiz = {
                    'percentage': latest.get('percentage'),
                    'passed': latest.get('passed'),
                    'submittedAt': latest.get('submittedAt'),
                    'score': latest.get('score')
                }

            modules_out.append({
                'moduleId': module_id,
                'moduleTitle': module_title,
                'latestQuiz': latestQuiz,
                'completed': bool(completion),
                'firstAttemptPassed': completion.get('firstAttemptPassed') if completion else None
            })

        return Response({
            'success': True,
            'modules': modules_out,
            'selfView': True
        })

    except Exception as e:
        logger.error(f"Error getting my module performance: {e}")
        return Response({"error": "Internal server error"}, status=500)

@api_view(['GET'])
def test_module_performance(request):
    """Test endpoint without authentication"""
    try:
        from training.views import TRAINING_MODULES
        from database.models.users import users as user_repo
        from database.models.mongoConnection import db
        
        organization_id = "ORG-542ABC3460"
        all_users = user_repo.get_users_by_organization(organization_id)
        org_employees = [u for u in all_users if u.get('role') == 'EMPLOYEE'][:5]  # First 5 users
        
        modules_out = []
        for module in TRAINING_MODULES[:2]:  # First 2 modules
            module_id = module.get('id')
            module_title = module.get('title')
            
            results = []
            for user in org_employees:
                user_id = user['userID']
                user_name = f"{user.get('firstName','')} {user.get('lastName','')}".strip()
                
                latest = db["quiz_results"].find_one({
                    "userID": user_id, 
                    "moduleId": str(module_id), 
                    "percentage": {"$ne": None, "$gt": 0}
                }, sort=[("percentage", -1)])
                
                latestQuiz = None
                if latest:
                    latestQuiz = {
                        'percentage': latest.get('percentage'),
                        'passed': latest.get('passed'),
                        'submittedAt': latest.get('submittedAt')
                    }
                
                results.append({
                    'userID': user_id,
                    'userName': user_name,
                    'department': user.get('department', 'Unknown'),
                    'latestQuiz': latestQuiz
                })
            
            modules_out.append({
                'moduleId': module_id,
                'moduleTitle': module_title,
                'results': results
            })
        
        return Response({
            'success': True,
            'modules': modules_out,
            'test': True
        })
        
    except Exception as e:
        return Response({"error": str(e)}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def debug_quiz_scores(request):
    """Debug endpoint to show all quiz scores for verification"""
    try:
        user_data = getattr(request, 'user_ctx', {})
        user_role = user_data.get('role') or getattr(request.user, 'role', None)
        organization_id = user_data.get('organizationID') or getattr(request.user, 'organizationID', None)
        
        allowed_admin_roles = ['SECURITYADMIN', 'ADMIN', 'ORGADMIN']
        if user_role not in allowed_admin_roles:
            return Response({"error": "Insufficient permissions"}, status=403)
        
        if not organization_id:
            return Response({"error": "Missing organization context"}, status=400)
        
        from database.models.mongoConnection import db
        from database.models.users import users as user_repo
        
        # Get specific users to debug
        target_users = ['USR-FD06FFB1F2F5', 'USR-37C601B73CA1']  # mona and muneeba
        
        debug_results = []
        
        for user_id in target_users:
            user = user_repo.get_user_by_userID(user_id)
            user_name = f"{user.get('firstName', '')} {user.get('lastName', '')}" if user else user_id
            
            # Get ALL quiz results for this user
            all_quizzes = list(db["quiz_results"].find(
                {"userID": user_id},
                {"moduleId": 1, "percentage": 1, "passed": 1, "submittedAt": 1, "score": 1}
            ).sort("submittedAt", 1))
            
            # Group by module
            by_module = {}
            for quiz in all_quizzes:
                module_id = quiz.get('moduleId')
                if module_id not in by_module:
                    by_module[module_id] = []
                by_module[module_id].append({
                    'percentage': quiz.get('percentage'),
                    'passed': quiz.get('passed'),
                    'score': quiz.get('score'),
                    'submittedAt': quiz.get('submittedAt').isoformat() if quiz.get('submittedAt') else None
                })
            
            # Find best score for each module
            best_scores = {}
            for module_id, quizzes in by_module.items():
                valid_quizzes = [q for q in quizzes if q['percentage'] is not None and q['percentage'] > 0]
                if valid_quizzes:
                    best_quiz = max(valid_quizzes, key=lambda x: x['percentage'])
                    best_scores[module_id] = best_quiz
                else:
                    best_scores[module_id] = None
            
            debug_results.append({
                'userID': user_id,
                'userName': user_name,
                'totalQuizAttempts': len(all_quizzes),
                'allQuizzesByModule': by_module,
                'bestScoresByModule': best_scores
            })
        
        return Response({
            'success': True,
            'debugResults': debug_results
        })
        
    except Exception as e:
        logger.error(f"Error in debug quiz scores: {e}")
        return Response({"error": str(e)}, status=500)