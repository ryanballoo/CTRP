# Backend/middleware/auth_middleware/auth_middleware.py

import re
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from utils.jwt_service import decode_token

class User:
    def __init__(self, user_id, role, organization_id):
        self.userID = user_id
        self.role = role
        self.organizationID = organization_id
        self.is_authenticated = True

class CustomJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None
        
        token = auth_header.split(' ')[1]
        payload = decode_token(token)
        
        if not payload:
            raise AuthenticationFailed('Invalid or expired token')
        
        user = User(
            user_id=payload.get('user_id'),
            role=payload.get('role'),
            organization_id=payload.get('organizationID')
        )
        
        return (user, token)

class AuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        path = request.path_info
        print("🔎 Incoming path:", repr(path))

        # List of completely open routes (no token required at all)
        open_paths = [
            "/api/users/login/",
            "/api/users/register/", 
            "/api/users/admin-signup/",
            "/api/users/test-signup/",
            "/health/",
            "/api/analytics/test-module-performance/",
        ]
        
        # ✅ MFA endpoints now handled by the views themselves
        # They check for mfa_setup_token in Authorization header
        # So we need to add them to open_paths to bypass middleware
        mfa_paths = [
            "/api/users/mfa/qr-code/",
            "/api/users/mfa/verify-setup/",
             "/api/users/mfa/reset/",
        ]
        
        # Combine both lists
        all_open_paths = open_paths + mfa_paths
        
        # Check for VPS notification endpoints (uses X-Auth-Token instead of JWT)
        if (path.startswith("/api/simulations/vps/") and 
            (path.endswith("/mark-sent/") or path.endswith("/campaign-callback/"))):
            print(f"➡️ Skipping JWT auth for VPS endpoint: {path}")
            return None

        # Check for tracking endpoints - only skip auth for basic tracking, not analytics
        if path.startswith("/track/") or path.startswith("/api/track/"):
            # Analytics endpoints require authentication - let DRF handle it
            if "/analytics/" in path:
                print(f"🔒 Analytics endpoint - letting DRF handle auth: {path}")
                return None  # Let DRF authentication handle it
            else:
                # Basic tracking endpoints (open, click, create) are public
                print(f"➡️ Skipping auth for basic tracking endpoint: {path}")
                return None

        # Check if path is in open routes or starts with /admin/
        if path in all_open_paths or path.startswith("/admin/"):
            print(f"➡️ Skipping middleware auth for: {path}")
            return None
        
        print(f"❌ Path '{path}' requires authentication")

        # Require JWT for all other paths
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header.startswith("Bearer "):
            print("❌ Missing or invalid Authorization header")
            return JsonResponse({"error": "Unauthorized: Missing token"}, status=401)

        token = auth_header.split(" ")[1]
        payload = decode_token(token)

        if not payload:
            print("❌ Invalid or expired token")
            return JsonResponse({"error": "Invalid or expired token"}, status=403)

        # Attach user context to request
        request.user_ctx = {
            "user_id": payload.get("user_id"),
            "role": payload.get("role"),
            "organizationID": payload.get("organizationID"),
        }
        print("✅ Auth successful:", request.user_ctx)
        return None