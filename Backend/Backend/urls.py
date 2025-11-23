from django.urls import path, include
from django.contrib import admin
from django.http import JsonResponse

def health_check(request):
    print("✓ Health endpoint reached")
    return JsonResponse({"status": "Backend is running"})

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/users/', include('users.urls')),   # existing
    path('api/simulations/', include('simulations.urls')),  
    path('api/ml/', include('ml.api.urls')),  # ML risk scoring endpoints
    path('api/notifications/', include('notifications.urls')),  # Notification endpoints
    path('track/', include('tracking.urls')),  # Email tracking endpoints
    path('api/training/', include('training.urls')),  # Training assignment endpoints
    path('api/quiz/', include('quiz.urls')),  # Quiz endpoints
    path('api/analytics/', include('analytics.urls')),  # Analytics endpoints
    path('health/', health_check),
]
