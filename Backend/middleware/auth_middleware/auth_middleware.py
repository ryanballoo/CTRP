# Backend/middleware/auth_middleware/auth_middleware.py
import re
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from utils.jwt_service import decode_token

class AuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        path = request.path_info
        print("🔎 Incoming path:", path)

        # List of open routes (regex patterns)
        open_patterns = [
            r"^/api/users/login/?$",
            r"^/api/users/register/?$",
            r"^/health/?$",
            r"^/admin/.*$",
        ]

        # Check if path matches any open route
        for pattern in open_patterns:
            if re.match(pattern, path):
                print(f"➡️ Skipping auth for: {path} (matched {pattern})")
                return None

        # Require JWT for all other paths
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header.startswith("Bearer "):
            print("❌ Missing or invalid Authorization header")
            return JsonResponse({"error": "Unauthorized: Missing token"}, status=401)

        token = auth_header.split(" ")[1]
        payload = decode_token(token)

        if not payload:
            print("❌ Invalid or expired token")
            return JsonResponse({"error": "Invalid or expired token"}, status=401)

        # Attach user context to request
        request.user_ctx = {
            "user_id": payload.get("user_id"),
            "role": payload.get("role"),
        }
        print("✅ Auth successful:", request.user_ctx)
        return None
