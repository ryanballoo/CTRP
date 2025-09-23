
from django.urls import path
from . import views

urlpatterns = [
    path('trigger/', views.trigger_simulation, name='trigger_simulation'),
    path('assign/', views.assign_simulation, name='assign_simulation'),
    path('track/', views.track_simulation, name='track_simulation'),
]
