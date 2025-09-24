# Backend/utils/drf_jwt_auth.py
from rest_framework import authentication, exceptions
from utils.jwt_service import decode_token

class JWTAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(' ')[1]
        payload = decode_token(token)
        if not payload:
            raise exceptions.AuthenticationFailed('Invalid or expired token')

        # Dummy user object with user_id and role
        user = type('User', (), {})()
        user.user_id = payload.get('user_id')
        user.role = payload.get('role')
        return (user, None)

