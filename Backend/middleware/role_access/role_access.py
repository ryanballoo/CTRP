# Date started: 06/09/2025
# Author: Gamuchirai Sambaza, modified by Suvin Krishna
# Purpose: Role-based access middleware integrated with Casbin

import os
import jwt
import casbin
from django.http import JsonResponse
from django.conf import settings

# --- CASBIN CONFIGURATION ---
BASE_DIR = settings.BASE_DIR
MODEL_CONF = os.path.join(BASE_DIR, "..", "Security", "rbac", "rbac_model.conf")
POLICY_CSV = os.path.join(BASE_DIR, "..", "Security", "rbac", "rbac_policy.csv")

# Initialize Casbin enforcer
enforcer = casbin.Enforcer(MODEL_CONF, POLICY_CSV)

class RoleBasedAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Allow open endpoints (login, register, etc.)
        open_paths = [
            "/api/users/login/",
            "/api/users/register/",
            "/api/users/admin-signup/",
            "/api/users/test-signup/",
            "/api/users/mfa/qr-code/",       
            "/api/users/mfa/verify-setup/",   
            "/api/users/mfa/reset/",
            "/health/",
            "/api/analytics/simple-test/",  # Test endpoint
        ]

        # Check for VPS notification endpoints (uses X-Auth-Token, not JWT)
        if (request.path.startswith("/api/simulations/vps/") and 
            (request.path.endswith("/mark-sent/") or request.path.endswith("/campaign-callback/"))):
            return self.get_response(request)
            
        # Check for tracking endpoints (public access for email tracking)
        if request.path.startswith("/track/") or request.path.startswith("/api/track/"):
            return self.get_response(request)
            
        # IMPORTANT: Check open paths FIRST before JWT validation
        if request.path in open_paths or request.path.startswith("/auth") or request.path.startswith("/admin/"):
            print(f"🟢 RBAC: Allowing open path {request.path}")
            return self.get_response(request)

        # Skip JWT validation entirely for open paths
        try:
            # --- JWT VALIDATION ---
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return JsonResponse({"error": "Unauthorized: Missing token"}, status=401)

            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

            user_role = payload.get("role")
            if not user_role:
                return JsonResponse({"error": "Unauthorized: Role not found in token"}, status=403)

            # --- CASBIN POLICY CHECK ---
            obj = request.path.strip("/")          # Resource
            act = "access"                         # Use consistent action
            
            # Debug output
            print(f"🔐 RBAC Check: Role={user_role}, Resource={obj}, Action={act}")
            
            # Reload policy to ensure latest changes are picked up
            enforcer.load_policy()
            
            # Check permission with original case first (SECURITYADMIN), then lowercase fallback
            allowed = enforcer.enforce(user_role, obj, act)
            print(f"🔐 RBAC Result (original case): {user_role}, {obj}, {act} ---> {allowed}")
            
            if not allowed:
                allowed = enforcer.enforce(user_role.lower(), obj, act)
                print(f"🔐 RBAC Result (lowercase): {user_role.lower()}, {obj}, {act} ---> {allowed}")
            
            # Fallback: if specific endpoint fails and it's under api/users/, try parent permission
            if not allowed and obj.startswith("api/users/"):
                allowed = enforcer.enforce(user_role, "api/users", act) or enforcer.enforce(user_role.lower(), "api/users", act)
                print(f"🔐 RBAC Fallback: Using parent permission 'api/users' ---> {allowed}")
            
            # Fallback: if specific endpoint fails and it's under api/ml/phishing/, try parent permission
            if not allowed and obj.startswith("api/ml/phishing/"):
                allowed = enforcer.enforce(user_role, "api/ml/phishing", act) or enforcer.enforce(user_role.lower(), "api/ml/phishing", act)
                print(f"🔐 RBAC Fallback: Using parent permission 'api/ml/phishing' ---> {allowed}")
            
            # Fallback: if specific endpoint fails and it's under api/simulations/, try parent permission
            if not allowed and obj.startswith("api/simulations/"):
                allowed = enforcer.enforce(user_role, "api/simulations", act) or enforcer.enforce(user_role.lower(), "api/simulations", act)
                print(f"🔐 RBAC Fallback: Using parent permission 'api/simulations' ---> {allowed}")
            
            # Fallback: if specific endpoint fails and it's under api/notifications/, try parent permission
            if not allowed and obj.startswith("api/notifications/"):
                allowed = enforcer.enforce(user_role, "api/notifications", act) or enforcer.enforce(user_role.lower(), "api/notifications", act)
                print(f"🔐 RBAC Fallback: Using parent permission 'api/notifications' ---> {allowed}")
            
            # Fallback: if specific endpoint fails and it's under api/quiz/, try parent permission
            if not allowed and obj.startswith("api/quiz/"):
                allowed = enforcer.enforce(user_role, "api/quiz", act) or enforcer.enforce(user_role.lower(), "api/quiz", act)
                print(f"🔐 RBAC Fallback: Using parent permission 'api/quiz' ---> {allowed}")
            
            # Fallback: if specific endpoint fails and it's under api/training/, try parent permission
            if not allowed and obj.startswith("api/training/"):
                allowed = enforcer.enforce(user_role, "api/training", act) or enforcer.enforce(user_role.lower(), "api/training", act)
                print(f"🔐 RBAC Fallback: Using parent permission 'api/training' ---> {allowed}")
            
            # Fallback: if specific endpoint fails and it's under api/analytics/, try parent permission
            if not allowed and obj.startswith("api/analytics/"):
                allowed = enforcer.enforce(user_role, "api/analytics", act) or enforcer.enforce(user_role.lower(), "api/analytics", act)
                print(f"🔐 RBAC Fallback: Using parent permission 'api/analytics' ---> {allowed}")

            if not allowed:
                return JsonResponse({"error": "Forbidden: Role not allowed by policy"}, status=403)

            # Attach role to request
            request.userRole = user_role

        except jwt.ExpiredSignatureError:
            return JsonResponse({"error": "Token expired"}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({"error": "Invalid Token"}, status=401)
        except Exception as e:
            return JsonResponse({"error": f"RBAC error: {str(e)}"}, status=500)

        return self.get_response(request)
