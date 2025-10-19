"""
ML API URL Configuration
========================

URL patterns for ML-related API endpoints
"""

from django.urls import path
from . import risk_scoring_api, clustering_api, anomaly_api, recommendations_api

urlpatterns = [
    # Risk Scoring Endpoints
    path('risk/predict/', risk_scoring_api.predict_user_risk, name='predict_user_risk'),
    path('risk/batch/', risk_scoring_api.batch_risk_assessment, name='batch_risk_assessment'),
    path('risk/train/', risk_scoring_api.train_risk_models, name='train_risk_models'),
    path('risk/history/', risk_scoring_api.get_risk_history, name='get_risk_history'),
    path('risk/status/', risk_scoring_api.get_model_status, name='get_model_status'),
    path('risk/comprehensive/', risk_scoring_api.comprehensive_risk_assessment, name='comprehensive_risk_assessment'),
    path('risk/simulation-impact/', risk_scoring_api.assess_simulation_impact, name='assess_simulation_impact'),
    
    # Clustering Endpoints
    path('clustering/analyze/', clustering_api.analyze_user_cluster, name='analyze_user_cluster'),
    path('clustering/batch/', clustering_api.batch_cluster_analysis, name='batch_cluster_analysis'),
    path('clustering/insights/', clustering_api.get_cluster_insights, name='get_cluster_insights'),
    path('clustering/train/', clustering_api.train_clustering_models, name='train_clustering_models'),
    
    # Anomaly Detection Endpoints
    path('anomaly/detect/', anomaly_api.detect_anomaly, name='detect_anomaly'),
    path('anomaly/alerts/', anomaly_api.get_anomaly_alerts, name='get_anomaly_alerts'),
    path('anomaly/train/', anomaly_api.train_anomaly_model, name='train_anomaly_model'),
    
    # Recommendations Endpoints
    path('recommendations/simulations/', recommendations_api.get_simulation_recommendations, name='get_simulation_recommendations'),
    path('recommendations/batch/', recommendations_api.batch_recommendations, name='batch_recommendations'),
]