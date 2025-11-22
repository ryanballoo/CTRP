from django.urls import path
from . import views

urlpatterns = [
    path('assign/', views.assign_training, name='assign_training'),
    path('modules/', views.get_training_modules, name='get_training_modules'),
    path('modules/<int:module_id>/', views.get_training_module, name='get_training_module'),
    path('lessons/complete/', views.mark_lesson_complete, name='mark_lesson_complete'),
    path('progress/', views.get_user_progress, name='get_user_progress'),
    path('progress/<int:module_id>/', views.get_user_progress, name='get_user_progress_module'),
    path('assignments/', views.get_user_assignments, name='get_user_assignments'),
]