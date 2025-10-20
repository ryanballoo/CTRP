# Backend/users/views.py
from rest_framework.decorators import api_view, permission_classes, authentication_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FileUploadParser
from django.views.decorators.csrf import csrf_exempt
from users.serializers import UserRegisterSerializer, UserLoginSerializer, AdminSignupSerializer, EmployeeDeletionSerializer, AdminAccountDeletionSerializer
from database.models.users import users as user_repo
from database.models.survey_responses import survey_responses as survey_repo
from database.models.risk_scores import risk_scores as risk_repo
from database.models.simulations import simulations as simulations_repo
from database.models.activity_logs.deletion_audit import log_employee_deletion, log_admin_deletion
from utils.security import hash_password, verify_password
from utils.jwt_service import create_token
from utils.jwt_auth import CustomJWTAuthentication
from ml.survey_risk import survey_risk_scorer
import datetime
import uuid
import logging
import csv
import io
import json
import secrets
import string

# ✅ AES import
from Security.encryption.aes_utils import encrypt, decrypt

logger = logging.getLogger(__name__)

# ----------------- LOGIN -----------------
@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    try:
        try:
            request_data = request.data
        except Exception as e:
            if "JSON parse error" in str(e) or "Expecting value" in str(e):
                logger.warning(f"JSON parse error in login: {str(e)}")
                return Response({
                    "error": "Invalid JSON format",
                    "message": "Request body contains malformed JSON"
                }, status=status.HTTP_400_BAD_REQUEST)
            else:
                raise
        
        serializer = UserLoginSerializer(data=request_data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        email = data["email"].lower().strip()
        user = user_repo.get_user_by_email(email)
        
        if not user:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        
        if "passwordHash" not in user:
            logger.error(f"User {email} missing password hash - corrupted data")
            return Response({
                "error": "Authentication error",
                "message": "User account data is corrupted"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        if not verify_password(user["passwordHash"], data["password"]):
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        user_id = user.get("userID") or str(user.get("_id"))
        user_repo.update_lastLogin(user_id)

        token = create_token(user_id=user_id, role=user.get("role"), email=email)

        return Response({
            "token": token,
            "userID": user_id,
            "role": user.get("role")
        }, status=status.HTTP_200_OK)
    
    except Exception as e:
        logger.error(f"Unexpected error during login: {e}")
        return Response({
            "error": "Internal server error",
            "message": "An unexpected error occurred during login"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ----------------- ADMIN SIGNUP -----------------
@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def admin_signup(request):
    try:
        try:
            request_data = request.data
        except Exception as e:
            if "JSON parse error" in str(e) or "Expecting value" in str(e):
                logger.warning(f"JSON parse error in admin signup: {str(e)}")
                return Response({
                    "error": "Invalid JSON format",
                    "message": "Request body contains malformed JSON"
                }, status=status.HTTP_400_BAD_REQUEST)
            else:
                raise
        
        serializer = AdminSignupSerializer(data=request_data)
        if not serializer.is_valid():
            logger.warning(f"Admin signup validation failed: {serializer.errors}")
            return Response({
                "error": "Validation failed",
                "details": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        email = data["adminEmail"]
        username = data["username"].lower()
        
        user_id = f"USR-{uuid.uuid4().hex[:12].upper()}"
        risk_id = f"RISK-{uuid.uuid4().hex[:12].upper()}"
        organization_id = data.get('organizationID')
        password_hash = hash_password(data["password"])

        survey_data = {
            'organizationName': data['organizationName'],
            'industryType': data['industryType'],
            'numEmployees': data['numberOfEmployees'],
            'location': data['location'],
            'trainingFrequency': data['trainingFrequency'],
            'dedicatedSecurityTeam': data['dedicatedSecurityTeam'],
            'securityTools': data['securityTools'],
            'incidentLast12Months': data['incidentLast12Months'],
            'mfaUsage': data.get('mfaUsage', 'No')
        }
        
        risk_assessment = survey_risk_scorer.calculate_risk_score(survey_data)

        # ✅ Encrypt department before storing
        encrypted_department = encrypt(f"{data['organizationName']} - Security")

        user_object_id = user_repo.create_user(
            userID=user_id,
            email=email,
            username=username,
            passwordHash=password_hash,
            role="SECURITYADMIN",
            department=encrypted_department,  # 🔐 Encrypted
            firstName=data['adminFirstName'],
            lastName=data['adminLastName'],
            individualRisk=risk_assessment['risk_score'],
            status="ACTIVE",
            organizationID=organization_id
        )

        survey_object_id = survey_repo.create_survey_response(
            organizationName=data['organizationName'],
            industryType=data['industryType'],
            numEmployees=data['numberOfEmployees'],
            location=data['location'],
            trainingFrequency=data['trainingFrequency'],
            dedicatedSecurityTeam=data['dedicatedSecurityTeam'],
            securityTools=data['securityTools'],
            incidentLast12Months=data['incidentLast12Months'],
            username=username,
            userID=user_id,
            organizationID=organization_id
        )

        risk_repo.create_risk_score(
            riskID=risk_id,
            userID=user_id,
            simulationID="SURVEY-INITIAL",
            department=encrypted_department,  # 🔐 Encrypted
            score=risk_assessment['risk_score'],
            riskLevel=risk_assessment['risk_level'],
            flagged=risk_assessment['risk_level'] == 'HIGH'
        )
        
        token = create_token(user_id=user_id, role="SECURITYADMIN")

        response_data = {
            "success": True,
            "message": "Admin account created successfully",
            "user": {
                "userID": user_id,
                "email": email,
                "username": username,
                "firstName": data['adminFirstName'],
                "lastName": data['adminLastName'],
                "role": "SECURITYADMIN",
                # ✅ Decrypt before sending back
                "department": decrypt(encrypted_department["ciphertext"], encrypted_department["nonce"]),
                "organization": data['organizationName']
            },
            "risk_assessment": risk_assessment,
            "authentication": {"token": token, "expires_in": "7 days"}
        }

        return Response(response_data, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Unexpected error during admin signup: {e}")
        return Response({
            "error": "Internal server error",
            "message": "An unexpected error occurred during signup"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ✅ Secure password generator (re-added)
def generate_secure_password(length=12):
    """Generate a secure random password"""
    characters = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(characters) for _ in range(length))

# ----------------- EMPLOYEE IMPORT -----------------
@csrf_exempt
@api_view(["POST"])
@parser_classes([MultiPartParser])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def import_employees(request):
    if not hasattr(request.user, 'role') or request.user.role != 'SECURITYADMIN':
        return Response({
            "error": "Insufficient permissions",
            "message": "Only SECURITYADMIN users can import employee accounts"
        }, status=status.HTTP_403_FORBIDDEN)
    
    admin_user = request.user
    admin_id = admin_user.user_id

    try:
        csv_file = request.FILES['file']
        file_data = csv_file.read().decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(file_data))
        created_employees = []
        errors = []

        for row in csv_reader:
            try:
                email = row['email'].strip().lower()
                first_name = row['firstName'].strip()
                last_name = row['lastName'].strip()
                department = row['department'].strip()
                username = f"{first_name.lower()}.{last_name.lower()}"
                password = row.get('password', '').strip() or generate_secure_password()
                user_id = f"USR-{uuid.uuid4().hex[:12].upper()}"

                password_hash = hash_password(password)

                # ✅ Encrypt department field before storage
                encrypted_department = encrypt(department)

                employee_doc = {
                    "userID": user_id,
                    "email": email,
                    "username": username,
                    "passwordHash": password_hash,
                    "firstName": first_name,
                    "lastName": last_name,
                    "department": encrypted_department,  # 🔐 Encrypted
                    "role": "EMPLOYEE",
                    "status": "ACTIVE",
                    "individualRisk": 0.0,
                    "accountCreation": datetime.datetime.utcnow(),
                    "organizationID": None,
                    "createdByAdmin": admin_id
                }

                from database.models.users.users import db, collectionName
                result = db[collectionName].insert_one(employee_doc)

                created_employees.append({
                    "userID": user_id,
                    "email": email,
                    "username": username,
                    "firstName": first_name,
                    "lastName": last_name,
                    # ✅ Decrypt before returning to frontend
                    "department": decrypt(encrypted_department["ciphertext"], encrypted_department["nonce"]),
                    "generatedPassword": password
                })

            except Exception as e:
                errors.append(str(e))
                continue
        
        response_data = {
            "success": True,
            "created_employees": created_employees,
            "errors": errors
        }

        return Response(response_data, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        logger.error(f"Error in import_employees: {e}")
        return Response({
            "error": "CSV import failed",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
