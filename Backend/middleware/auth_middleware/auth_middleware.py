# Backend/middleware/auth_middleware/auth_middleware.py
import re
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from utils.jwt_service import decode_token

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
            "/api/users/verify-mfa/",  # ✅ full API path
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
