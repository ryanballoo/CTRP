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
        print("🔎 Path type:", type(path))
        print("🔎 Path length:", len(path))

        # List of open routes - simple string matching
        open_paths = [
            "/api/users/login/",
            "/api/users/register/", 
            "/api/users/admin-signup/",  # Allow admin signup without authentication
            "/health/",
        ]
        
        # Check for VPS notification endpoint (uses X-Auth-Token instead of JWT)
        if path.startswith("/api/simulations/vps/") and path.endswith("/mark-sent/"):
            print(f"➡️ Skipping JWT auth for VPS endpoint: {path}")
            return None

        # Check if path is in open routes or starts with /admin/
        print("🔍 Checking against open_paths:", open_paths)
        print("🔍 Path in open_paths?", path in open_paths)
        print("🔍 Path starts with /admin/?", path.startswith("/admin/"))
        
        if path in open_paths or path.startswith("/admin/"):
            print(f"➡️ Skipping auth for: {path}")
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
