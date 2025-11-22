from django.urls import path
from . import views

urlpatterns = [
    path('submit/', views.submit_quiz_result, name='submit_quiz_result'),
    path('results/', views.get_quiz_results, name='get_quiz_results'),
    path('stats/', views.get_user_training_stats, name='get_user_training_stats'),
    path('questions/<int:module_id>/', views.get_quiz_questions, name='get_quiz_questions'),
    path('debug/', views.debug_database, name='debug_database'),
    path('test/', views.test_quiz_api, name='test_quiz_api'),
]