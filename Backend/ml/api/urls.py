"""
ML API URL Configuration
========================

URL patterns for ML-related API endpoints
"""

from django.urls import path
from . import risk_scoring_api, clustering_api, anomaly_api, recommendations_api, phishing_api

urlpatterns = [
    # Risk Scoring Endpoints
    path('risk/predict/', risk_scoring_api.predict_user_risk, name='predict_user_risk'),
    path('risk/batch/', risk_scoring_api.batch_risk_assessment, name='batch_risk_assessment'),
    path('risk/train/', risk_scoring_api.train_risk_models, name='train_risk_models'),
    path('risk/history/', risk_scoring_api.get_risk_history, name='get_risk_history'),
    path('risk/status/', risk_scoring_api.get_model_status, name='get_model_status'),
    path('risk/comprehensive/', risk_scoring_api.comprehensive_risk_assessment, name='comprehensive_risk_assessment'),
    path('risk/simulation-impact/', risk_scoring_api.assess_simulation_impact, name='assess_simulation_impact'),
    path('risk/my-score/', risk_scoring_api.get_my_risk_score, name='get_my_risk_score'),
    path('risk/organization-overview/', risk_scoring_api.get_organization_risk_overview, name='get_organization_risk_overview'),
    path('risk/dashboard-data/', risk_scoring_api.get_dashboard_data, name='get_dashboard_data'),
    
    # Clustering Endpoints
    path('clustering/analyze/', clustering_api.analyze_user_cluster, name='analyze_user_cluster'),
    path('clustering/batch/', clustering_api.batch_cluster_analysis, name='batch_cluster_analysis'),
    path('clustering/insights/', clustering_api.get_cluster_insights, name='get_cluster_insights'),
    path('clustering/organization/', clustering_api.get_organization_clusters, name='get_organization_clusters'),
    path('clustering/train/', clustering_api.train_clustering_models, name='train_clustering_models'),
    
    # Anomaly Detection Endpoints
    path('anomaly/detect/', anomaly_api.detect_anomaly, name='detect_anomaly'),
    path('anomaly/alerts/', anomaly_api.get_anomaly_alerts, name='get_anomaly_alerts'),
    path('anomaly/train/', anomaly_api.train_anomaly_model, name='train_anomaly_model'),
    
    # Recommendations Endpoints
    path('recommendations/simulations/', recommendations_api.get_simulation_recommendations, name='get_simulation_recommendations'),
    path('recommendations/batch/', recommendations_api.batch_recommendations, name='batch_recommendations'),
    
    # Phishing Generation Endpoints
    path('phishing/', phishing_api.list_phishing_emails, name='list_phishing_emails'),  # GET /api/ml/phishing/
    path('phishing/generate/', phishing_api.generate_phishing_email, name='generate_phishing_email'),
    path('phishing/list/', phishing_api.list_phishing_emails, name='list_phishing_emails_alt'),  # Alternative route
    path('phishing/statistics/', phishing_api.get_phishing_statistics, name='get_phishing_statistics'),
    path('phishing/templates/', phishing_api.get_phishing_templates, name='get_phishing_templates'),
    path('phishing/test-connection/', phishing_api.test_llama_connection, name='test_llama_connection'),
    path('phishing/health-check/', phishing_api.simple_health_check, name='simple_health_check'),
    path('phishing/<str:simulation_id>/approve/', phishing_api.approve_phishing_email, name='approve_phishing_email'),
    path('phishing/<str:simulation_id>/launch/', phishing_api.launch_phishing_simulation, name='launch_phishing_simulation'),
    path('phishing/<str:simulation_id>/', phishing_api.get_phishing_email_details, name='get_phishing_email_details'),
]