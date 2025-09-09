from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from utils.jwt_service import decode_token


class AuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # 🔎 Debug print to confirm middleware is running
        print("🔥 AuthenticationMiddleware running for:", request.path)

        # Paths that do not require authentication
        open_paths = [
            "/api/users/login",
            "/api/users/register",
            "/health/",
            "/admin/",
        ]

        # Normalize request path (remove trailing slash for consistent matching)
        normalized_path = request.path.rstrip("/")
        normalized_open = [p.rstrip("/") for p in open_paths]

        # Skip auth check if path matches open paths
        if any(normalized_path.startswith(p) for p in normalized_open):
            print("➡️ Skipping auth for:", normalized_path)
            return None

        # Check for Authorization header
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header.startswith("Bearer "):
            print("❌ Missing or invalid Authorization header on:", normalized_path)
            return JsonResponse({"error": "Authorization header missing or invalid"}, status=401)

        # Extract and decode token
        token = auth_header.split(" ")[1]
        payload = decode_token(token)

        if not payload:
            print("❌ Invalid or expired token for:", normalized_path)
            return JsonResponse({"error": "Invalid or expired token"}, status=401)

        # Attach user context to request
        request.user_ctx = {
            "user_id": payload.get("user_id"),
            "role": payload.get("role"),
        }

        print("✅ Auth successful for user:", request.user_ctx)
        return None
