"""
URL Configuration for Email Tracking App
"""

from django.urls import path
from . import views
from . import mongodb_analytics as mongodb_views

app_name = 'tracking'

urlpatterns = [
    # Email tracking endpoints
    path('open/<uuid:tracking_id>/', views.track_email_open, name='track_open'),
    path('pixel/<uuid:tracking_id>/', views.track_email_open, name='track_pixel'),  # Alias for VPS compatibility
    path('click/<uuid:tracking_id>/', views.track_email_click, name='track_click'),
    path('engagement/<uuid:tracking_id>/', views.track_engagement, name='track_engagement'),
    
    # VPS Integration endpoints
    path('create/', views.create_tracking_record, name='create_tracking_record'),
    
    # Statistics and analytics
    path('stats/<uuid:tracking_id>/', views.get_tracking_stats, name='email_stats'),
    path('stats/', views.get_tracking_stats, name='simulation_stats'),
    path('analytics/', views.get_detailed_analytics, name='detailed_analytics'),
    
    # Preview and testing
    path('preview/<uuid:tracking_id>/', views.email_preview, name='email_preview'),
    path('test-open/<uuid:tracking_id>/', views.test_tracking_open, name='test_tracking_open'),
    
    # MongoDB-based Employee Analytics Endpoints (replacing Django-based)
    path('analytics/organization/dashboard/', views.organization_analytics_dashboard, name='org_analytics_dashboard'),  # Keep original for compatibility
    path('analytics/employee/<str:employee_id>/', views.employee_detailed_analytics, name='employee_analytics'),
    path('analytics/organization/high-risk/', views.organization_high_risk_employees, name='org_high_risk_employees'),
    path('analytics/organization/high-risk-employees/', views.organization_high_risk_employees, name='org_high_risk_employees_alias'),
    path('analytics/process-risk/', views.process_employee_interaction_risk, name='process_interaction_risk'),
    path('analytics/simulation/<str:simulation_id>/participants/', views.simulation_participants, name='simulation_participants'),
    path('analytics/recent-simulations/', views.recent_simulations, name='recent_simulations'),
    path('analytics/employee-history/', views.employee_interaction_history, name='employee_interaction_history'),
    
    # NEW: MongoDB Analytics Endpoints (Primary - Better Performance)
    path('mongodb/analytics/organization/', mongodb_views.organization_analytics_dashboard_mongodb, name='mongodb_org_analytics'),
    path('mongodb/analytics/employee/<str:employee_id>/', mongodb_views.employee_detailed_analytics_mongodb, name='mongodb_employee_analytics'),
    path('mongodb/analytics/high-risk/', mongodb_views.high_risk_employees_mongodb, name='mongodb_high_risk'),
    path('mongodb/analytics/health/', mongodb_views.get_analytics_health_check, name='mongodb_health_check'),
    
    # Alternative simplified endpoints for frontend compatibility
    path('api/organization/analytics/', mongodb_views.get_organization_analytics, name='simple_org_analytics'),
]