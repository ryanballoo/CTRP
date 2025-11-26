from django.urls import path
from . import views, activity_views, session_tracking, auto_update, simple_views

urlpatterns = [
    # Old analytics endpoints
    path('track-login/', views.track_login, name='track_login'),
    path('track-page-visit/', views.track_page_visit, name='track_page_visit'),
    path('track-session-duration/', views.track_session_duration, name='track_session_duration'),
    path('user-analytics/', views.get_user_analytics, name='get_user_analytics'),
    path('organization-analytics/', views.get_organization_analytics, name='get_organization_analytics'),
    
    # New activity tracking endpoints
    path('activity/track-login/', activity_views.track_user_login, name='track_user_login'),
    path('activity/track-page-visit/', activity_views.track_user_page_visit, name='track_user_page_visit'),
    path('activity/track-session-duration/', activity_views.track_user_session_duration, name='track_user_session_duration'),
    path('activity/user/', activity_views.get_user_activity_data, name='get_user_activity_data'),
    path('activity/organization/', activity_views.get_organization_activity_data, name='get_organization_activity_data'),
    
    # Real-time session tracking
    path('session/start/', session_tracking.start_session, name='start_session'),
    path('session/activity/', session_tracking.update_activity, name='update_activity'),
    path('session/end/', session_tracking.end_session, name='end_session'),
    path('session/stats/', session_tracking.get_session_stats, name='get_session_stats'),
    
    # Auto-update analytics
    path('auto-update/', auto_update.auto_update_analytics, name='auto_update_analytics'),
    
    # Debug endpoints
    path('debug/', views.debug_analytics_data, name='debug_analytics_data'),
    path('debug/quiz-scores/', views.debug_quiz_scores, name='debug_quiz_scores'),
    path('module-performance/', views.get_module_performance, name='get_module_performance'),
    path('module-performance/self/', views.get_my_module_performance, name='get_my_module_performance'),
    
    # Simple test endpoint
    path('simple-test/', simple_views.simple_user_analytics, name='simple_user_analytics'),
    path('test-module-performance/', views.test_module_performance, name='test_module_performance'),
]