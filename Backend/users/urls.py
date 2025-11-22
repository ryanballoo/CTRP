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
    
    # Deletion Endpoints
    path("employees/delete/", views.delete_employee_accounts, name="delete_employee_accounts"),
    path("admin/delete/", views.delete_admin_account, name="delete_admin_account"),
    
    # Department and Organization Endpoints
    path("departments/", views.get_departments, name="get_departments"),
    path("departments/<str:department_name>/users/", views.get_department_users, name="get_department_users"),
    path("organization/info/", views.get_organization_info, name="get_organization_info"),
    path("organization/risk-score/", views.get_organization_risk_score, name="get_organization_risk_score"),
]
