#Date started: 06/09/2025
#Author: Gamuchirai Sambaza & Suvin Krishna
#Purpose: Role-based access middleware integrated with Casbin RBAC

import os
import jwt
import casbin
from django.http import JsonResponse
from django.conf import settings

# --- Casbin Config ---
BASE_DIR = settings.BASE_DIR
MODEL_CONF = os.path.join(BASE_DIR, "Security", "rbac", "model.conf")
POLICY_CSV = os.path.join(BASE_DIR, "Security", "rbac", "policy.csv")
enforcer = casbin.Enforcer(MODEL_CONF, POLICY_CSV)

class RoleBasedAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Open routes that don’t require authentication
        open_paths = [
            "/api/users/login/",
            "/api/users/register/",
            "/api/users/admin-signup/",
            "/health/",
        ]

        # Skip open paths or admin panel or Keycloak endpoints
        if (
            request.path in open_paths
            or request.path.startswith("/admin/")
            or request.path.startswith("/auth")
        ):
            return self.get_response(request)

        try:
            # Extract JWT token
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return JsonResponse({"error": "Unauthorized: Missing token"}, status=401)

            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

            # Extract role and user_id
            role = payload.get("role")
            username = payload.get("user_id")

            if not role:
                return JsonResponse({"error": "Unauthorized: Role not found"}, status=403)

            # Clean the URL path (Casbin needs it clean)
            obj = request.path.strip("/")
            act = request.method.lower()

            # --- Check Casbin permission ---
            allowed = enforcer.enforce(role, obj, "access")

            if not allowed:
                return JsonResponse({"error": "Forbidden: Role not allowed"}, status=403)

            # Attach user role to request for downstream use
            request.userRole = role
            request.username = username

        except jwt.ExpiredSignatureError:
            return JsonResponse({"error": "Token expired"}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({"error": "Invalid Token"}, status=401)
        except Exception as e:
            return JsonResponse({"error": f"RBAC middleware error: {str(e)}"}, status=500)

        return self.get_response(request)