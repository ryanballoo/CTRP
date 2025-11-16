from django.urls import path
from . import views

urlpatterns = [
    path('submit/', views.submit_quiz_result, name='submit_quiz_result'),
    path('results/', views.get_quiz_results, name='get_quiz_results'),
    path('stats/', views.get_user_training_stats, name='get_user_training_stats'),
]