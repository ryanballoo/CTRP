"""
ML API URL Configuration
========================

URL patterns for ML-related API endpoints
"""

from django.urls import path
from . import risk_scoring_api

urlpatterns = [
    # Risk Scoring Endpoints
    path('risk/predict/', risk_scoring_api.predict_user_risk, name='predict_user_risk'),
    path('risk/batch/', risk_scoring_api.batch_risk_assessment, name='batch_risk_assessment'),
    path('risk/train/', risk_scoring_api.train_risk_models, name='train_risk_models'),
    path('risk/history/', risk_scoring_api.get_risk_history, name='get_risk_history'),
    path('risk/status/', risk_scoring_api.get_model_status, name='get_model_status'),
    path('risk/comprehensive/', risk_scoring_api.comprehensive_risk_assessment, name='comprehensive_risk_assessment'),
    path('risk/simulation-impact/', risk_scoring_api.assess_simulation_impact, name='assess_simulation_impact'),
]