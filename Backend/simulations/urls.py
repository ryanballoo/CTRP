
from django.urls import path
from . import views
from .edit_view import edit_simulation, get_edit_history

urlpatterns = [
    path('trigger/', views.trigger_simulation, name='trigger_simulation'),
    path('assign/', views.assign_simulation, name='assign_simulation'),
    path('track/', views.track_simulation, name='track_simulation'),
    path('<str:simulation_id>/edit/', edit_simulation, name='edit_simulation'),
    path('<str:simulation_id>/edit/history/', get_edit_history, name='simulation_edit_history'),
]
