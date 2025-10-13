# Backend/users/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Note: register endpoint removed - admin accounts created via admin-signup only
    path("login/", views.login, name="login"),
    path("me/", views.me, name="me"),
    path("admin-signup/", views.admin_signup, name="admin_signup"),
    path("import-employees/", views.import_employees, name="import_employees"),
    
    # Employee Management
    path("employees/", views.employee_list, name="employee_list"),
]
