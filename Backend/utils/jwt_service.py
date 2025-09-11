import os
import datetime
import jwt
from dotenv import load_dotenv
load_dotenv()

SECRET = os.getenv("DJANGO_SECRET_KEY", "change-me")

def create_token(user_id: str, role: str, expires_hours: int = 1) -> str:
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=expires_hours),
        "iat": datetime.datetime.utcnow()
    }
    token = jwt.encode(payload, SECRET, algorithm="HS256")
    # In PyJWT >=2 token is str; return as str
    return token

def decode_token(token: str):
    try:
        return jwt.decode(token, SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
