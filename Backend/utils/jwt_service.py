# Backend/utils/jwt_service.py
import datetime
import jwt
from django.conf import settings  # use Django settings

SECRET = settings.SECRET_KEY

def create_token(user_id: str, role: str, email: str = None, organizationID: str = None, expires_hours: int = 1) -> str:
    payload = {
        "user_id": user_id,  # Keep for backward compatibility with auth middleware
        "userID": user_id,   # Add for test compatibility 
        "role": role,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=expires_hours),
        "iat": datetime.datetime.utcnow()
    }
    if email:
        payload["email"] = email
    if organizationID:
        payload["organizationID"] = organizationID
    token = jwt.encode(payload, SECRET, algorithm="HS256")
    # PyJWT >= 2 returns str
    return token

def decode_token(token: str):
    try:
        return jwt.decode(token, SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
