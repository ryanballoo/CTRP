# Backend/users/views.py
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from users.serializers import UserRegisterSerializer, UserLoginSerializer
from database.models.users import users as user_repo
from utils.security import hash_password, verify_password
from utils.jwt_service import create_token
from utils.jwt_auth import CustomJWTAuthentication
import datetime

# ----------------- REGISTER -----------------
@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    serializer = UserRegisterSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    email = data["email"].lower().strip()

    if user_repo.get_user_by_email(email):
        return Response({"error": "Email already registered"}, status=status.HTTP_400_BAD_REQUEST)

    userID = data.get("userID") or f"USR-{int(datetime.datetime.utcnow().timestamp())}"
    password_hash = hash_password(data["password"])
    department = data.get("department", "General")

    try:
        inserted_id = user_repo.create_user(
            userID=userID,
            email=email,
            passwordHash=password_hash,
            role="SECURITYADMIN",
            department=department,
            individualRisk=0.0,
            status="ACTIVE"
        )
    except Exception as e:
        return Response({"error": f"Failed to create user: {e}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return Response(
        {"message": "User created", "userID": userID, "id": inserted_id, "role": "SECURITYADMIN"},
        status=status.HTTP_201_CREATED
    )

# ----------------- LOGIN -----------------
@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    serializer = UserLoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    email = data["email"].lower().strip()

    user = user_repo.get_user_by_email(email)
    if not user or not verify_password(user["passwordHash"], data["password"]):
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

    user_id = user.get("userID") or str(user.get("_id"))
    user_repo.update_lastLogin(user_id)

    # ✅ Create JWT token
    token = create_token(user_id=user_id, role=user.get("role"))

    return Response({
        "token": token,
        "userID": user_id,
        "role": user.get("role")
    }, status=status.HTTP_200_OK)

# ----------------- CURRENT USER -----------------
@api_view(["GET"])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def me(request):
    user = request.user
    return Response({
        "userID": getattr(user, "user_id", None),
        "role": getattr(user, "role", None)
    }, status=status.HTTP_200_OK)