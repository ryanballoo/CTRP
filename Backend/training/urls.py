from django.urls import path
from . import views

urlpatterns = [
    path('assign/', views.assign_training, name='assign_training'),
    path('modules/', views.get_training_modules, name='get_training_modules'),
    path('assignments/', views.get_user_assignments, name='get_user_assignments'),
]