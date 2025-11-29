# Backend/users/urls.py
from django.urls import path
from . import views
from .logout_view import logout_user
#from test_view import test_admin_signup

urlpatterns = [
    # Note: register endpoint removed - admin accounts created via admin-signup only
    path("login/", views.login, name="login"),
    path("me/", views.me, name="me"),
    path("admin-signup/", views.admin_signup, name="admin_signup"),
    #path("test-signup/", test_admin_signup, name="test_admin_signup"),
    path("import-employees/", views.import_employees, name="import_employees"),
    path("mfa/qr-code/", views.get_mfa_qr_code, name="get_mfa_qr_code"),
    path("mfa/verify-setup/", views.verify_mfa_setup, name="verify_mfa_setup"),
     path("mfa/reset/", views.reset_mfa, name="reset_mfa"),
    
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
    path("logout/", logout_user, name="logout"),
]
