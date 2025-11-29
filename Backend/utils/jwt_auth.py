# Backend/utils/jwt_auth.py
from rest_framework import authentication, exceptions
from database.models.users import users as user_repo
from .jwt_service import decode_token

# URLs that don’t require JWT
EXEMPT_URLS = [
    "/api/users/login/",
    "/api/users/register/",
]

class CustomJWTAuthentication(authentication.BaseAuthentication):
    """
    Authenticate requests using JWT token from utils.jwt_service
    """

    def authenticate(self, request):
        if request.path in EXEMPT_URLS:
            return None

        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != "Bearer":
            raise exceptions.AuthenticationFailed("Invalid Authorization header")

        token = parts[1]
        payload = decode_token(token)
        if not payload:
            raise exceptions.AuthenticationFailed("Invalid or expired token")

        user_id = payload.get("user_id")
        user_data = user_repo.get_user_by_userID(user_id)
        if not user_data:
            raise exceptions.AuthenticationFailed("User not found")

        user = type("User", (), {})()
        user.user_id = user_data["userID"]
        user.userID = user_data["userID"]  # Add for API compatibility
        user.role = user_data["role"]
        user.organizationID = user_data.get("organizationID")
        user.email = user_data.get("email")
        user.is_authenticated = True

        return (user, token)