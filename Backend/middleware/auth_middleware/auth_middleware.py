import jwt 
from django.conf import settings
from django.http import JsonResponse 
from django.utils.deprecation import MiddlewareMixin
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError

#middleware for JWT-based authentication
class AuthenticationMiddleware(MiddlewareMixin):

    def processRequest(self, request):

        #skip these paths:
        openPaths = ["/api/auth/login", "/api/auth/register"]
        if any(request.path.startswith(p) for p in openPaths):
            return None

        #extract authorization header
        authHeader = request.META.get("HTTP_AUTHORIZATION", "")
        if not authHeader.startswith("Bearer "):
            return JsonResponse({"error": "Authorization header missing or invalid"}, status=401)
        token = authHeader.split(" ")[1]

        #decode the JWT token
        try:
            decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            request.user = decoded 
        except jwt.ExpiredSignatureError:
            return JsonResponse({"error": "Token Expired"}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({"error": "Invalid Token"}, status=401)

        return None 




