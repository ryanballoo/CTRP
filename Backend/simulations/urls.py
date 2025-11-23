
from django.urls import path
from . import views
from .edit_view import edit_simulation, get_edit_history
from .launch_view import launch_simulation
from .email_sending import send_email_campaign

urlpatterns = [
    path('trigger/', views.trigger_simulation, name='trigger_simulation'),
    path('assign/', views.assign_simulation, name='assign_simulation'),
    path('track/', views.track_simulation, name='track_simulation'),
    path('send/', send_email_campaign, name='send_email_campaign'),
    path('<str:simulation_id>/edit/', edit_simulation, name='edit_simulation'),
    path('<str:simulation_id>/edit/history/', get_edit_history, name='simulation_edit_history'),
    path('<str:simulation_id>/launch/', launch_simulation, name='simulation_launch'),
    path('<str:simulation_id>/save-draft/', views.save_simulation_draft, name='save_simulation_draft'),
    path('<str:simulation_id>/delete/', views.delete_simulation, name='delete_simulation'),
    # VPS-specific endpoint for marking simulations as sent (automated)
    path('vps/<str:simulation_id>/mark-sent/', views.vps_mark_simulation_sent, name='vps_mark_simulation_sent'),
    # VPS campaign completion callback endpoint
    path('vps/<str:simulation_id>/campaign-callback/', views.vps_campaign_callback, name='vps_campaign_callback'),
]
