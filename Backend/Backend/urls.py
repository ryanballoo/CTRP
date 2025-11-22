from django.urls import path, include
from django.contrib import admin
from django.http import JsonResponse

def health_check(request):
    print("✓ Health endpoint reached")
    return JsonResponse({"status": "Backend is running"})

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/users/', include('users.urls')),
    path('api/simulations/', include('simulations.urls')),
    path('api/ml/', include('ml.api.urls')),
    path('health/', health_check),
]
