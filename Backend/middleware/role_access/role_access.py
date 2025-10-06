#Date started: 06/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Role-based access middleware skeleton

import jwt 
from django.http import JsonResponse 
from django.conf import settings 

#EXAMPLE ROLES 
ALLOWED_ROLES = {
    "ADMIN": ["/admin", "/manage-users", "/assign-simulation", "/api/users/import-employees"],
    "SECURITYADMIN": ["/admin", "/manage-users", "/assign-simulation", "/api/users/import-employees", "/api/users/"],
    "MANAGER": ["/dashboard", "/reports", "/department-progress"],
    "EMPLOYEE": ["/training", "/simulations", "/profile"]
    }

#this will check the user's JWT token, extract their role and ensure they only access allowed endpoints
class RoleBasedAccessMiddleware:
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip authentication for open routes
        open_paths = [
            "/api/users/login/",
            "/api/users/register/",
            "/api/users/admin-signup/",  # Allow admin signup without authentication
            "/health/",
        ]
        
        if request.path in open_paths or request.path.startswith("/admin/") or request.path.startswith("/auth"):
            return self.get_response(request)

        try:

            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                return JsonResponse({"error": "Unauthorized: Missing token"}, status=401)

            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])

            userRole = payload.get("role")
            if not userRole:
                return JsonResponse({"error": "Unauthorized: Role not found"}, status=403)

            #check role permissions 
            allowedPaths = ALLOWED_ROLES.get(userRole, [])
            if not any(request.path.startswith(path) for path in allowedPaths):
                return JsonResponse({"error": "Forbidden: Role not allowed"}, status=403)

            #attach role to request for later use 
            request.userRole = userRole

        except jwt.ExpiredSignatureError:
            return JsonResponse({"error": "Token expired"}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({"error": "Invalid Token"}, status=401)
        except Exception as e:
            return JsonResponse({"error": f"Authorization error: {str(e)}"}, status=500)

        return self.get_response(request)

