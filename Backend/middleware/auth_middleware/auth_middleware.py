from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from utils.jwt_service import decode_token

class AuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        open_paths = [
            "/api/users/login",
            "/api/users/register",
            "/health/",
            "/admin/",
        ]

        if any(request.path.startswith(p) for p in open_paths):
            return None

        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header.startswith("Bearer "):
            return JsonResponse({"error": "Authorization header missing or invalid"}, status=401)

        token = auth_header.split(" ")[1]
        payload = decode_token(token)

        if not payload:
            return JsonResponse({"error": "Invalid or expired token"}, status=401)

        request.user_ctx = {"user_id": payload.get("user_id"), "role": payload.get("role")}
        return None
