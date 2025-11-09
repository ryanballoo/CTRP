"""
Task API URLs
"""
from django.urls import path
from . import task_api, manual_trigger_api

urlpatterns = [
    path('email/', task_api.trigger_email_task, name='trigger_email_task'),
    path('report/', task_api.trigger_report_generation, name='trigger_report_generation'),
    path('ml-retrain/', task_api.trigger_ml_retraining, name='trigger_ml_retraining'),
    path('batch-risk/', task_api.trigger_batch_risk_update, name='trigger_batch_risk_update'),
    path('status/<str:task_id>/', task_api.get_task_status, name='get_task_status'),
    path('manual-risk-update/', manual_trigger_api.manual_risk_update, name='manual_risk_update'),
    path('simulate-event/', manual_trigger_api.simulate_completion_event, name='simulate_completion_event'),
]