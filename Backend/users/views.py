# Backend/users/views.py
from rest_framework.decorators import api_view, permission_classes, authentication_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FileUploadParser
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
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
import qrcode
import base64

logger = logging.getLogger(__name__)

# ============================================================================
# USER CREATION FLOW DOCUMENTATION
# ============================================================================
# 
# ADMIN ACCOUNTS:
# - Must be created ONLY via admin_signup endpoint (/api/users/admin-signup/)
# - Includes mandatory survey responses and triggers initial company risk scoring
# - Role is always enforced as SECURITYADMIN
# - Required for accessing admin dashboard and managing the system
# 
# EMPLOYEE ACCOUNTS:
# - Must NOT be created via any public registration endpoint
# - Created exclusively via CSV import performed by authenticated admin (/api/users/import-employees/)
# - Role is set to EMPLOYEE with baseline risk score of 0.0
# - Passwords can be provided in CSV or auto-generated securely
# - No survey or risk scoring required at creation time
# 
# ============================================================================

# ============================================================================
# LOGIN ENDPOINT WITH MFA SUPPORT
# ============================================================================

@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    """
    Multi-step login with password + TOTP MFA
    
    Step 1: Email + password (no OTP) → Check if MFA configured
        - If MFA configured → Return MFA_REQUIRED
        - If MFA NOT configured → Return MFA_NOT_CONFIGURED with setup token
    Step 2: Email + password + OTP → Returns SUCCESS with tokens + role
    """
    try:
        email = request.data.get("email", "").lower().strip()
        password = request.data.get("password")
        otp = request.data.get("otp")
        
        # Basic validation
        if not (email and password):
            return Response({
                "error": "Missing credentials",
                "message": "Email and password are required"
            }, status=400)
        
        # Check if user exists in Django
        user = user_repo.get_user_by_email(email)
        if not user:
            return Response({
                "error": "Invalid credentials"
            }, status=401)
        
        # Verify password first
        if "passwordHash" not in user:
            logger.error(f"User {email} missing password hash")
            return Response({
                "error": "Authentication error"
            }, status=500)
        
        if not verify_password(user["passwordHash"], password):
            return Response({
                "error": "Invalid credentials"
            }, status=401)
        
        user_id = user.get("userID") or str(user.get("_id"))
        user_role = user.get("role")
        
        # ✅ STEP 1: If no OTP provided, check if MFA is configured in Django
        if not otp:
            # Check if user has TOTP configured in Django
            if not user.get("totp_configured") or not user.get("totp_secret"):
                # ✅ Generate temporary MFA setup token
                from utils.jwt_service import create_token
                
                mfa_setup_token = create_token(
                    user_id=user_id,
                    role="MFA_SETUP",  # Special role for setup only
                    email=email,
                    organizationID=user.get("organizationID")
                )
                
                logger.info(f"MFA_NOT_CONFIGURED for {email}")
                return Response({
                    "status": "MFA_NOT_CONFIGURED",
                    "message": "Please set up two-factor authentication",
                    "userID": user_id,
                    "email": email,
                    "mfa_setup_token": mfa_setup_token
                }, status=200)
            
            # TOTP is configured - request OTP code
            logger.info(f"MFA_REQUIRED for {email}")
            return Response({
                "status": "MFA_REQUIRED",
                "message": "Please enter your 6-digit authenticator code",
                "userID": user_id,
                "email": email
            }, status=200)
        
        # ✅ STEP 2: OTP provided, verify against Django's stored TOTP secret
        try:
            # Get user's TOTP secret from Django
            if not user.get("totp_secret"):
                return Response({
                    "error": "MFA not configured",
                    "message": "Please set up MFA first"
                }, status=401)
            
            # Verify OTP against stored secret
            import pyotp
            totp = pyotp.TOTP(user["totp_secret"])
            
            if not totp.verify(otp, valid_window=1):
                logger.warning(f"Invalid OTP provided by {email}")
                return Response({
                    "error": "Invalid OTP code",
                    "message": "Please check your authenticator code and try again"
                }, status=401)
            
            logger.info(f"✅ OTP verified successfully for {email}")
            
            # Generate our own JWT token (not using Keycloak token)
            from utils.jwt_service import create_token
            token = create_token(
                user_id=user_id,
                role=user_role,
                email=email,
                organizationID=user.get("organizationID")
            )
            
            # Update last login in Django
            user_repo.update_lastLogin(user_id)
            
            # Track login session in analytics
            try:
                from database.models.user_analytics import user_analytics as analytics_repo
                analytics_repo.increment_session_count(user_id, user.get("organizationID"))
                analytics_repo.calculate_weekly_metrics(user_id, user.get("organizationID"))
            except Exception as analytics_error:
                logger.warning(f"Failed to track login analytics for {user_id}: {analytics_error}")
            
            # Trigger async risk calculation for admin's organization on login
            try:
                from utils.admin_login_hooks import trigger_risk_calculation_on_admin_login
                trigger_risk_calculation_on_admin_login(user_id, user.get("organizationID"))
            except Exception as risk_error:
                logger.warning(f"Failed to trigger async risk calculation on admin login: {risk_error}")
            
            # Return success with tokens and role
            return Response({
                "status": "SUCCESS",
                "access_token": token,
                "refresh_token": token,  # Using same token for now
                "userID": user_id,
                "email": email,
                "role": user_role
            }, status=200)
            
        except Exception as verify_error:
            logger.error(f"❌ OTP verification failed for {email}: {verify_error}")
            return Response({
                "error": "Invalid OTP code",
                "message": "Please check your authenticator code and try again"
            }, status=401)
        
    except Exception as e:
        logger.error(f"Unexpected error during login: {e}")
        return Response({
            "error": "Internal server error"
        }, status=500)
    
# ============================================================================
# ME ENDPOINT
# ============================================================================

@api_view(["GET"])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def me(request):
    user = request.user
    return Response({
        "userID": getattr(user, "user_id", None),
        "role": getattr(user, "role", None)
    }, status=status.HTTP_200_OK)

# ============================================================================
# ADMIN SIGNUP WITH SURVEY AND RISK SCORING ENDPOINT
# ============================================================================

@csrf_exempt
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def admin_signup(request):
    """
    Admin signup endpoint with comprehensive survey risk scoring.
    
    This is the ONLY way to create admin accounts in the system.
    
    Features:
    - Creates SECURITYADMIN account with survey-based risk assessment
    - Processes comprehensive security survey responses
    - Computes initial company risk score using survey scoring algorithm
    - Stores linked data across users, survey_responses, and risk_scores collections
    - Generates JWT token for immediate authentication
    
    Business Rules:
    - All admin accounts MUST go through this endpoint (no alternative registration)
    - Survey responses are mandatory for proper risk assessment
    - Role is automatically enforced as SECURITYADMIN
    - Initial risk scoring establishes baseline for company security posture
    
    Returns:
    - User account data, risk assessment, authentication token, and next steps
    """
    try:
        # Check for JSON parsing errors by accessing request.data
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
                raise  # Re-raise other exceptions
        
        # Validate request data
        serializer = AdminSignupSerializer(data=request_data)
        if not serializer.is_valid():
            logger.warning(f"Admin signup validation failed: {serializer.errors}")
            return Response({
                "error": "Validation failed",
                "details": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        email = data["adminEmail"]
        username = data["username"].lower()  # Ensure username is lowercase
        plain_password = data["password"]
        
        # Serializer has already validated uniqueness - trust the validation
        # DB unique indexes provide final guardrail against race conditions
        
        # Generate unique IDs
        user_id = f"USR-{uuid.uuid4().hex[:12].upper()}"
        risk_id = f"RISK-{uuid.uuid4().hex[:12].upper()}"
        
        # 🆔 Extract organization ID generated by serializer
        organization_id = data.get('organizationID')
        logger.info(f"Creating admin with organization ID: {organization_id}")
        
        # Hash password
        password_hash = hash_password(plain_password)
        
        # Prepare survey data for risk scoring (map field names)
        survey_data = {
            'organizationName': data['organizationName'],
            'industryType': data['industryType'],
            'numEmployees': data['numberOfEmployees'],  # Map numberOfEmployees -> numEmployees
            'location': data['location'],
            'trainingFrequency': data['trainingFrequency'],
            'dedicatedSecurityTeam': data['dedicatedSecurityTeam'],
            'securityTools': data['securityTools'],
            'incidentLast12Months': data['incidentLast12Months'],
            'mfaUsage': data.get('mfaUsage', 'No')
        }
        
        # Calculate risk score using survey data
        logger.info(f"Calculating risk score for organization: {data['organizationName']}")
        risk_assessment = survey_risk_scorer.calculate_risk_score(survey_data)
        
        # Create user account
        logger.info(f"Creating SECURITYADMIN account for {email}")
        try:
            user_object_id = user_repo.create_user(
                userID=user_id,
                email=email,
                username=username,
                passwordHash=password_hash,
                role="SECURITYADMIN",
                department=f"{data['organizationName']} - Security",
                firstName=data['adminFirstName'],
                lastName=data['adminLastName'],
                status="ACTIVE",
                organizationID=organization_id  # 🔗 Link admin to organization
            )
            logger.info(f"User created successfully with ID: {user_id}")
        except Exception as e:
            error_str = str(e)
            # Handle MongoDB duplicate key errors (race condition)
            if "E11000" in error_str or "duplicate key" in error_str.lower():
                logger.error(f"Duplicate key error during user creation: {error_str}")
                return Response({
                    "error": "Duplicate account",
                    "message": "An account with this email or username already exists"
                }, status=status.HTTP_400_BAD_REQUEST)
            else:
                logger.error(f"Failed to create user: {e}")
                return Response({
                    "error": "Failed to create user account", 
                    "message": "Internal server error during account creation"
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Store survey responses
        logger.info(f"Storing survey responses for user: {user_id}")
        try:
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
                organizationID=organization_id  # 🔗 Link survey to organization
            )
            logger.info(f"Survey response stored successfully")
        except Exception as e:
            logger.error(f"Failed to store survey response: {e}")
            # Don't fail the entire signup if survey storage fails
            survey_object_id = None
        
        # Store organization risk score in dedicated collection
        logger.info(f"Storing organization risk assessment for: {organization_id}")
        try:
            from database.models.mongoConnection import db
            from datetime import datetime
            
            org_risk_entry = {
                "organizationID": organization_id,
                "risk_score": risk_assessment['risk_score'],
                "risk_level": risk_assessment['risk_level'],
                "assessment_type": "INITIAL_SURVEY",
                "timestamp": datetime.utcnow(),
                "created_by": user_id,
                "metadata": {
                    "survey_responses": "Initial organization assessment",
                    "organization_name": data['organizationName'],
                    "industry_type": data['industryType'],
                    "employee_count": data['numberOfEmployees'],
                    "risk_factors": risk_assessment['risk_factors'],
                    "recommendations": risk_assessment['recommendations']
                }
            }
            
            result = db["organization_risk_scores"].insert_one(org_risk_entry)
            logger.info(f"Organization risk score stored successfully: {result.inserted_id}")
            risk_object_id = str(result.inserted_id)
        except Exception as e:
            logger.error(f"Failed to store organization risk score: {e}")
            # Don't fail the entire signup if risk score storage fails
            risk_object_id = None
        
        # Generate JWT token for immediate login
        token = create_token(
            user_id=user_id, 
            role="SECURITYADMIN", 
            email=email,
            organizationID=organization_id
        )
        
        # Prepare success response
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
                "organization": data['organizationName'],
                "organizationID": organization_id,  # 🆔 Include organization ID in response
                "department": f"{data['organizationName']} - Security"
            },
            "risk_assessment": {
                "risk_score": risk_assessment['risk_score'],
                "risk_level": risk_assessment['risk_level'],
                "risk_factors": risk_assessment['risk_factors'],
                "recommendations": risk_assessment['recommendations']
            },
            "authentication": {
                "token": token,
                "expires_in": "7 days"
            },
            "next_steps": [
                "Complete your security profile setup",
                "Set up Multi-Factor Authentication (MFA) for enhanced security",
                "Review and implement security recommendations",
                "Set up your first security simulation"
            ]
        }
        
        logger.info(f"Admin signup completed successfully for {email} with risk score: {risk_assessment['risk_score']} ({risk_assessment['risk_level']})")
        
        return Response(response_data, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Unexpected error during admin signup: {e}")
        return Response({
            "error": "Internal server error",
            "message": "An unexpected error occurred during signup"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============================================================================
# EMPLOYEE IMPORT VIA CSV ENDPOINT
# ============================================================================

def generate_secure_password(length=12):
    """Generate a secure random password"""
    characters = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(characters) for _ in range(length))


@csrf_exempt
@api_view(["POST"])
@parser_classes([MultiPartParser])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def import_employees(request):
    """
    CSV import endpoint for bulk employee account creation.
    
    This is the ONLY way to create employee accounts in the system.
    
    Access Control:
    - Restricted to authenticated SECURITYADMIN role only
    - Ensures only admins can manage employee accounts
    
    CSV Format:
    - Required headers: firstName, lastName, email, department
    - Optional headers: username (auto-generated if not provided), password (auto-generated if not provided)
    
    Features:
    - Validates email and username uniqueness across all users
    - Auto-generates secure passwords when not provided in CSV
    - Creates accounts with role=EMPLOYEE and baseline risk score (0.0)
    - Provides detailed success/error reporting for each row
    - Handles database errors gracefully with proper error messages
    
    Business Rules:
    - Employee accounts cannot be self-registered or created via public endpoints
    - All employee accounts have baseline security risk until first assessment
    - Passwords are securely hashed using the same utility as admin accounts
    - Department assignment is mandatory for organizational structure
    
    Returns:
    - Summary of import results, created accounts, and any processing errors
    """
    # Check if user has SECURITYADMIN role
    if not hasattr(request.user, 'role') or request.user.role != 'SECURITYADMIN':
        return Response({
            "error": "Insufficient permissions",
            "message": "Only SECURITYADMIN users can import employee accounts"
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Fetch Admin & Organization Context
    admin_user = request.user
    admin_id = admin_user.user_id
    
    # Fetch the organization linked to this admin
    try:
        from database.models.survey_responses import survey_responses as survey_repo
        # Get organization data including organizationID
        organization = survey_repo.db[survey_repo.collectionName].find_one({"userID": admin_id})
        
        if not organization:
            return Response({
                "error": "Organization not found",
                "message": "The admin uploading this file has no associated organization. Please complete the admin signup process first."
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Use the organizationID field instead of MongoDB _id for consistency
        organization_id = organization.get("organizationID")
        if not organization_id:
            # Fallback for legacy data without organizationID
            organization_id = str(organization["_id"])
            logger.warning(f"Admin {admin_id} using legacy organization linking (MongoDB _id)")
        
        logger.info(f"Admin {admin_id} importing employees for organization {organization_id}")
        
    except Exception as org_e:
        logger.error(f"Error fetching organization for admin {admin_id}: {org_e}")
        return Response({
            "error": "Organization lookup failed",
            "message": "Unable to verify organization association. Please contact support."
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    # Check if file was uploaded
    if 'file' not in request.FILES:
        return Response({
            "error": "No file uploaded",
            "message": "Please provide a CSV file with employee data"
        }, status=status.HTTP_400_BAD_REQUEST)
    
    csv_file = request.FILES['file']
    
    # Validate file type
    if not csv_file.name.endswith('.csv'):
        return Response({
            "error": "Invalid file type", 
            "message": "Please upload a CSV file"
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Validate file size (limit to 10MB for now - adjust based on requirements)
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB in bytes
    if csv_file.size > MAX_FILE_SIZE:
        return Response({
            "error": "File too large",
            "message": f"CSV file must be smaller than {MAX_FILE_SIZE // (1024*1024)}MB. Consider splitting large files or contact admin for bulk import assistance."
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Read and decode CSV file
        # NOTE: For very large files (>50MB), consider streaming approach:
        # - Use csv.DictReader directly on csv_file (TextIOWrapper)
        # - Process rows in batches (e.g., 1000 rows at a time)
        # - Implement progress tracking and partial success handling
        file_data = csv_file.read().decode('utf-8')
        csv_reader = csv.DictReader(io.StringIO(file_data))
        
        # Validate required headers with flexible matching
        required_headers = ['firstName', 'lastName', 'email', 'department']
        optional_headers = ['username', 'password']
        
        # Create case-insensitive header mapping
        header_mapping = {}
        if csv_reader.fieldnames:
            for field in csv_reader.fieldnames:
                # Strip BOM and whitespace
                field_clean = field.strip().lstrip('\ufeff').lower()
                if field_clean in ['firstname', 'first_name', 'first name']:
                    header_mapping['firstName'] = field
                elif field_clean in ['lastname', 'last_name', 'last name']:
                    header_mapping['lastName'] = field
                elif field_clean in ['email', 'email_address', 'emailaddress']:
                    header_mapping['email'] = field
                elif field_clean in ['department', 'dept', 'division']:
                    header_mapping['department'] = field
                elif field_clean in ['username', 'user_name', 'login']:
                    header_mapping['username'] = field
                elif field_clean in ['password', 'pwd', 'pass']:
                    header_mapping['password'] = field
        
        print(f"CSV headers found: {csv_reader.fieldnames}")
        print(f"Header mapping: {header_mapping}")
        
        missing_headers = [h for h in required_headers if h not in header_mapping]
        if missing_headers:
            return Response({
                "error": "Missing required CSV headers",
                "message": f"Missing: {', '.join(missing_headers)}. Found: {', '.join(csv_reader.fieldnames or [])}. Expected: firstName, lastName, email, department"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        created_employees = []
        errors = []
        row_number = 1
        
        # Track duplicates within the same CSV file
        seen_emails = set()
        seen_usernames = set()
        
        for row in csv_reader:
            row_number += 1
            
            try:
                # Extract and validate data using header mapping
                first_name = row[header_mapping['firstName']].strip()
                last_name = row[header_mapping['lastName']].strip()
                email = row[header_mapping['email']].strip().lower()
                department = row[header_mapping['department']].strip()
                # Updated username generation: firstname.lastname (without "emp_" prefix)
                username_field = header_mapping.get('username')
                username = (row.get(username_field, '').strip() if username_field else '') or f"{first_name.lower()}.{last_name.lower()}"
                username = username.lower()
                password_field = header_mapping.get('password')
                password = (row.get(password_field, '').strip() if password_field else '') or generate_secure_password()
                
                # Basic validation
                if not first_name or len(first_name) < 1:
                    errors.append(f"Row {row_number}: First name is required")
                    continue
                    
                if not last_name or len(last_name) < 1:
                    errors.append(f"Row {row_number}: Last name is required")
                    continue
                    
                if not email or '@' not in email:
                    errors.append(f"Row {row_number}: Valid email address is required")
                    continue
                    
                if not department:
                    errors.append(f"Row {row_number}: Department is required")
                    continue
                
                # Check for duplicates within the CSV file first
                if email in seen_emails:
                    errors.append(f"Row {row_number}: Duplicate email {email} found in CSV file")
                    continue
                seen_emails.add(email)
                
                if username in seen_usernames:
                    errors.append(f"Row {row_number}: Duplicate username {username} found in CSV file")
                    continue
                seen_usernames.add(username)
                
                # Check for duplicates in database
                try:
                    existing_user = user_repo.get_user_by_email(email)
                    if existing_user:
                        errors.append(f"Row {row_number}: Email {email} already exists")
                        continue
                        
                    existing_username = user_repo.get_user_by_username(username)
                    if existing_username:
                        errors.append(f"Row {row_number}: Username {username} already exists")
                        continue
                except Exception as db_e:
                    errors.append(f"Row {row_number}: Database error checking duplicates - {str(db_e)}")
                    continue
                
                # Generate unique user ID
                user_id = f"USR-{uuid.uuid4().hex[:12].upper()}"
                
                # Hash password
                password_hash = hash_password(password)
                
                # Create employee account with organization linking
                try:
                    logger.info(f"Creating employee: {email} ({username})")
                    
                    # Manually construct employee document with organization fields
                    employee_doc = {
                        "userID": user_id,
                        "email": email.lower().strip(),
                        "username": username.lower().strip(),
                        "passwordHash": password_hash,
                        "firstName": first_name.strip(),
                        "lastName": last_name.strip(),
                        "department": department.strip(),
                        "role": "EMPLOYEE",
                        "status": "ACTIVE",
                        "risk_score": 0,  # Baseline risk for employees
                        "accountCreation": datetime.datetime.utcnow(),
                        "lastLogin": None,
                        # New organization linking fields
                        "organizationID": organization_id,
                        "createdByAdmin": admin_id
                    }
                    
                    # Insert the employee document directly into users collection
                    from database.models.users.users import db, collectionName
                    result = db[collectionName].insert_one(employee_doc)
                    user_object_id = str(result.inserted_id)
                    
                    logger.info(f"Employee created successfully: {user_id} -> {user_object_id}")
                    
                    created_employees.append({
                        "userID": user_id,
                        "email": email,
                        "username": username.lower(),
                        "firstName": first_name,
                        "lastName": last_name,
                        "department": department,
                        "generatedPassword": password if not row.get('password') else None
                    })
                    
                    logger.info(f"Employee account created: {email} (ID: {user_id})")
                    
                except Exception as create_e:
                    error_str = str(create_e)
                    logger.error(f"Employee creation failed for {email}: {error_str}")
                    if "E11000" in error_str or "duplicate key" in error_str.lower():
                        errors.append(f"Row {row_number}: Duplicate account detected for {email}")
                    else:
                        errors.append(f"Row {row_number}: Failed to create account for {email} - {error_str}")
                    continue
                    
            except Exception as row_e:
                errors.append(f"Row {row_number}: Error processing row - {str(row_e)}")
                continue
        
        # Update organization risk score based on employee averages
        if created_employees:
            try:
                from utils.organization_risk_updater import update_organization_risk_from_employees
                update_organization_risk_from_employees(organization_id)
                logger.info(f"Updated organization risk score after importing {len(created_employees)} employees")
            except Exception as e:
                logger.warning(f"Failed to update organization risk score: {e}")
        
        # Prepare response summary
        response_data = {
            "success": True,
            "message": "Employee import completed",
            "summary": {
                "total_processed": row_number - 1,
                "employees_created": len(created_employees),
                "errors_count": len(errors)
            },
            "created_employees": created_employees,
            "errors": errors
        }
        
        if errors:
            logger.warning(f"Employee import completed with {len(errors)} errors")
        else:
            logger.info(f"Employee import completed successfully - {len(created_employees)} accounts created")
        
        return Response(response_data, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Unexpected error during employee import: {e}")
        return Response({
            "error": "CSV processing failed",
            "message": f"An error occurred while processing the CSV file: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============================================================================
# EMPLOYEE LIST ENDPOINT
# ============================================================================

@api_view(["GET"])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def employee_list(request):
    """
    Employee List API for Admin Dashboard
    
    Returns a list of all employees under the authenticated admin's organization.
    Supports filtering by department and search functionality.
    
    Query Parameters:
    - department: Filter by specific department
    - search: Search in name or email fields
    - status: Filter by account status (ACTIVE, INACTIVE, DISABLED)
    
    Returns:
    - List of employees with display-optimized data
    - Total count and filtering information
    - Pagination support (future enhancement)
    """
    
    # Verify admin permissions
    user_data = getattr(request, 'user_ctx', {})
    user_role = user_data.get('role')
    
    if user_role != 'SECURITYADMIN':
        return Response({
            "error": "Insufficient permissions",
            "message": "Only SECURITYADMIN users can access employee data"
        }, status=status.HTTP_403_FORBIDDEN)

    try:
        # Get admin's organizationID for filtering
        admin_id = user_data.get('user_id')        # First, get admin's organizationID from user record
        admin_data = user_repo.get_user_by_userID(admin_id)
        if not admin_data:
            return Response({
                "error": "Admin user not found",
                "message": "Could not locate admin user data"
            }, status=status.HTTP_404_NOT_FOUND)
        
        organization_id = admin_data.get('organizationID')
        
        # Fallback to survey-based organization lookup for backward compatibility
        if not organization_id:
            try:
                admin_survey = survey_repo.get_survey_by_user(admin_id)
                if admin_survey and admin_survey.get('organizationID'):
                    organization_id = admin_survey.get('organizationID')
                else:
                    logger.error(f"No organization found for admin {admin_id}")
                    return Response({
                        "error": "Organization not found",
                        "message": "No organization associated with this admin account"
                    }, status=status.HTTP_404_NOT_FOUND)
            except Exception as e:
                logger.error(f"Error fetching admin organization: {e}")
                return Response({
                    "error": "Organization lookup failed",
                    "message": "Could not determine admin's organization"
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Build query filters
        query = {
            "organizationID": organization_id,
            "role": "EMPLOYEE"
        }
        
        # Apply query parameters
        department_filter = request.GET.get('department')
        if department_filter:
            query['department'] = department_filter
        
        status_filter = request.GET.get('status')
        if status_filter:
            query['status'] = status_filter.upper()
        
        search_term = request.GET.get('search')
        if search_term:
            # MongoDB text search on name and email fields
            search_regex = {"$regex": search_term, "$options": "i"}
            query["$or"] = [
                {"firstName": search_regex},
                {"lastName": search_regex},
                {"email": search_regex}
            ]
        
        # Get employees from database
        try:
            employees_collection = user_repo.get_users_collection()
            employees = list(employees_collection.find(query, {
                "_id": 1,
                "userID": 1,
                "firstName": 1,
                "lastName": 1,
                "email": 1,
                "department": 1,
                "role": 1,
                "status": 1,
                "accountCreation": 1,
                "lastLogin": 1,
                "risk_score": 1,
                "organizationID": 1,
                "createdByAdmin": 1
            }).sort("accountCreation", -1))  # Most recent first
            
            # Convert MongoDB ObjectId to string for JSON serialization
            for employee in employees:
                if '_id' in employee:
                    employee['_id'] = str(employee['_id'])
            
        except Exception as e:
            logger.error(f"Database query failed for admin {admin_id}: {e}")
            return Response({
                "error": "Database query failed",
                "message": "Could not retrieve employee data"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Serialize employee data
        from users.employee_serializers import EmployeeListSerializer
        serializer = EmployeeListSerializer(employees, many=True)
        
        # Get ALL unique departments for filter options (not just from filtered results)
        # This ensures dropdown always shows all available departments
        try:
            all_departments_query = {
                "organizationID": organization_id,
                "role": "EMPLOYEE",
                "department": {"$exists": True, "$ne": None, "$ne": ""}
            }
            all_employees_cursor = employees_collection.find(all_departments_query, {"department": 1})
            all_departments = list(set([emp.get('department') for emp in all_employees_cursor if emp.get('department')]))
            all_departments.sort()
        except Exception as e:
            logger.warning(f"Could not fetch all departments for admin {admin_id}: {e}")
            # Fallback to departments from current results
            all_departments = list(set([emp.get('department') for emp in employees if emp.get('department')]))
            all_departments.sort()
        
        # Response with metadata
        response_data = {
            "success": True,
            "data": {
                "employees": serializer.data,
                "total_count": len(employees),
                "organization_id": organization_id,
                "filters": {
                    "departments": all_departments,
                    "applied_filters": {
                        "department": department_filter,
                        "status": status_filter,
                        "search": search_term
                    }
                }
            }
        }
        
        logger.info(f"Employee list retrieved successfully for admin {admin_id}: {len(employees)} employees")
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Unexpected error in employee_list for admin {admin_id}: {e}")
        return Response({
            "error": "Employee list retrieval failed",
            "message": "An unexpected error occurred while retrieving employee data"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============================================================================
# EMPLOYEE DELETION ENDPOINT
# ============================================================================

@csrf_exempt
@api_view(["DELETE"])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def delete_employee_accounts(request):
    """
    Employee Deletion API for SECURITYADMIN
    
    Deletes multiple employee accounts under the authenticated admin's organization.
    Includes comprehensive audit logging and cascading data cleanup.
    
    Requires:
    - SECURITYADMIN role authentication
    - Valid JWT token
    - Organization-scoped permission validation
    
    Request Body:
    {
        "employeeIDs": ["USR-001", "USR-002", ...]
    }
    
    Returns:
    - Deletion success summary
    - Failed deletion details if any
    - Comprehensive audit trail
    """
    
    # Verify admin permissions
    if not hasattr(request.user, 'role') or request.user.role != 'SECURITYADMIN':
        return Response({
            "error": "Insufficient permissions",
            "message": "Only SECURITYADMIN users can delete employee accounts"
        }, status=status.HTTP_403_FORBIDDEN)
    
    try:
        # Validate request data
        serializer = EmployeeDeletionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "error": "Invalid request data",
                "details": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        employee_ids = serializer.validated_data['employeeIDs']
        admin_user = request.user
        admin_id = admin_user.user_id
        
        # Get admin's organizationID for validation
        admin_data = user_repo.get_user_by_userID(admin_id)
        if not admin_data:
            return Response({
                "error": "Admin user not found",
                "message": "Could not locate admin user data"
            }, status=status.HTTP_404_NOT_FOUND)
        
        organization_id = admin_data.get('organizationID')
        if not organization_id:
            # Fallback to survey-based organization lookup
            admin_survey = survey_repo.get_survey_by_user(admin_id)
            if admin_survey and admin_survey.get('organizationID'):
                organization_id = admin_survey.get('organizationID')
            else:
                return Response({
                    "error": "Organization not found",
                    "message": "No organization associated with this admin account"
                }, status=status.HTTP_404_NOT_FOUND)
        
        # Validate employee ownership and gather data for deletion
        employees_collection = user_repo.get_users_collection()
        employees_to_delete = []
        validation_errors = []
        
        for employee_id in employee_ids:
            employee = employees_collection.find_one({
                "userID": employee_id,
                "organizationID": organization_id,
                "role": "EMPLOYEE"
            })
            
            if not employee:
                validation_errors.append({
                    "employeeID": employee_id,
                    "error": "Employee not found or does not belong to your organization"
                })
            else:
                employees_to_delete.append(employee)
        
        # Return validation errors if any
        if validation_errors:
            return Response({
                "error": "Employee validation failed",
                "message": "Some employees could not be validated for deletion",
                "validation_errors": validation_errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Perform cascading deletions
        deletion_results = []
        failed_deletions = []
        successful_employee_ids = []
        
        for employee in employees_to_delete:
            employee_id = employee['userID']
            employee_email = employee.get('email', 'unknown')
            employee_name = f"{employee.get('firstName', '')} {employee.get('lastName', '')}".strip()
            
            try:
                # Start deletion process
                deletion_success = True
                cleanup_results = {
                    "user_account": False,
                    "survey_responses": False,
                    "risk_scores": False,
                    "simulations": False
                }
                
                # 1. Delete user account
                if user_repo.delete_user(employee_id):
                    cleanup_results["user_account"] = True
                    logger.info(f"Deleted user account for {employee_id}")
                else:
                    deletion_success = False
                    logger.error(f"Failed to delete user account for {employee_id}")
                
                # 2. Delete survey responses
                try:
                    if survey_repo.delete_survey(employee_id):
                        cleanup_results["survey_responses"] = True
                        logger.info(f"Deleted survey responses for {employee_id}")
                    else:
                        logger.warning(f"No survey responses found for {employee_id}")
                        cleanup_results["survey_responses"] = True  # Not an error if none exist
                except Exception as e:
                    logger.warning(f"Error deleting survey responses for {employee_id}: {e}")
                    # Continue with other deletions
                
                # 3. Delete risk scores (using repository function)
                try:
                    deleted_risks = risk_repo.delete_risks_by_user(employee_id)
                    if deleted_risks >= 0:  # 0 is valid if no risks exist
                        cleanup_results["risk_scores"] = True
                        logger.info(f"Deleted {deleted_risks} risk scores for {employee_id}")
                    else:
                        logger.warning(f"Failed to delete risk scores for {employee_id}")
                except Exception as e:
                    logger.warning(f"Error deleting risk scores for {employee_id}: {e}")
                
                # 4. Delete simulations (using repository function)
                try:
                    deleted_sims = simulations_repo.delete_simulations_by_user(employee_id)
                    if deleted_sims >= 0:  # 0 is valid if no simulations exist
                        cleanup_results["simulations"] = True
                        logger.info(f"Deleted {deleted_sims} simulations for {employee_id}")
                    else:
                        logger.warning(f"Failed to delete simulations for {employee_id}")
                except Exception as e:
                    logger.warning(f"Error deleting simulations for {employee_id}: {e}")
                
                if deletion_success and cleanup_results["user_account"]:
                    deletion_results.append({
                        "employeeID": employee_id,
                        "email": employee_email,
                        "name": employee_name,
                        "status": "deleted",
                        "cleanup_results": cleanup_results
                    })
                    successful_employee_ids.append(employee_id)
                    logger.info(f"Successfully deleted employee {employee_id} by admin {admin_id}")
                else:
                    failed_deletions.append({
                        "employeeID": employee_id,
                        "email": employee_email,
                        "name": employee_name,
                        "error": "Primary account deletion failed",
                        "cleanup_results": cleanup_results
                    })
                    
            except Exception as e:
                logger.error(f"Unexpected error deleting employee {employee_id}: {e}")
                failed_deletions.append({
                    "employeeID": employee_id,
                    "email": employee_email,
                    "name": employee_name,
                    "error": f"Deletion failed: {str(e)}"
                })
        
        # Log bulk deletion audit after all individual deletions
        try:
            audit_result = log_employee_deletion(
                admin_id=admin_id,
                employee_ids=employee_ids,
                deleted_count=len(successful_employee_ids),
                skipped_count=len(failed_deletions),
                additional_data={
                    "organization_id": organization_id,
                    "deletion_results": deletion_results,
                    "failed_deletions": failed_deletions
                }
            )
            logger.info(f"Logged employee deletion audit: {audit_result}")
        except Exception as e:
            logger.error(f"Failed to log deletion audit: {e}")
        
        # Prepare response
        total_requested = len(employee_ids)
        total_successful = len(deletion_results)
        total_failed = len(failed_deletions)
        
        response_data = {
            "success": total_failed == 0,
            "message": f"Deleted {total_successful} of {total_requested} employee accounts",
            "summary": {
                "total_requested": total_requested,
                "successful_deletions": total_successful,
                "failed_deletions": total_failed,
                "organization_id": organization_id,
                "deleted_by_admin": admin_id
            },
            "deletion_results": deletion_results
        }
        
        if failed_deletions:
            response_data["failed_deletions"] = failed_deletions
        
        # Include audit ID if available
        if 'audit_result' in locals() and audit_result:
            response_data["audit_id"] = audit_result
        
        response_status = status.HTTP_200_OK if total_failed == 0 else status.HTTP_207_MULTI_STATUS
        return Response(response_data, status=response_status)
        
    except Exception as e:
        logger.error(f"Unexpected error in delete_employee_accounts for admin {admin_id}: {e}")
        return Response({
            "error": "Employee deletion failed",
            "message": "An unexpected error occurred during employee deletion"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============================================================================
# ADMIN ACCOUNT DELETION ENDPOINT
# ============================================================================

@csrf_exempt
@api_view(["DELETE"])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
def delete_admin_account(request):
    """
    Admin Account Self-Deletion API
    
    Allows SECURITYADMIN to delete their own account along with the entire organization.
    This is a destructive operation that removes all associated data.
    
    Requires:
    - SECURITYADMIN role authentication
    - Valid confirmation string in request body
    - Self-deletion only (admin can only delete their own account)
    
    Request Body:
    {
        "confirmation": "DELETE_MY_ACCOUNT"
    }
    
    Returns:
    - Deletion confirmation with audit details
    - Complete cleanup summary
    """
    
    # Verify admin permissions
    if not hasattr(request.user, 'role') or request.user.role != 'SECURITYADMIN':
        return Response({
            "error": "Insufficient permissions",
            "message": "Only SECURITYADMIN users can delete admin accounts"
        }, status=status.HTTP_403_FORBIDDEN)
    
    try:
        # Validate request data
        serializer = AdminAccountDeletionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "error": "Invalid confirmation",
                "details": serializer.errors,
                "required_confirmation": "DELETE_MY_ACCOUNT"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        admin_user = request.user
        admin_id = admin_user.user_id
        
        # Get admin's complete data and organization
        admin_data = user_repo.get_user_by_userID(admin_id)
        if not admin_data:
            return Response({
                "error": "Admin user not found",
                "message": "Could not locate admin user data"
            }, status=status.HTTP_404_NOT_FOUND)
        
        admin_email = admin_data.get('email', 'unknown')
        admin_name = f"{admin_data.get('firstName', '')} {admin_data.get('lastName', '')}".strip()
        organization_id = admin_data.get('organizationID')
        
        if not organization_id:
            # Fallback to survey-based organization lookup
            admin_survey = survey_repo.get_survey_by_user(admin_id)
            if admin_survey and admin_survey.get('organizationID'):
                organization_id = admin_survey.get('organizationID')
            else:
                return Response({
                    "error": "Organization not found",
                    "message": "No organization associated with this admin account"
                }, status=status.HTTP_404_NOT_FOUND)
        
        # Get all employees in the organization for cleanup
        employees_collection = user_repo.get_users_collection()
        organization_employees = list(employees_collection.find({
            "organizationID": organization_id,
            "role": "EMPLOYEE"
        }, {"userID": 1, "email": 1, "firstName": 1, "lastName": 1}))
        
        # Start comprehensive deletion process
        cleanup_summary = {
            "organization_employees_deleted": 0,
            "admin_account_deleted": False,
            "survey_responses_deleted": 0,
            "risk_scores_deleted": 0,
            "simulations_deleted": 0,
            "organization_data_deleted": False
        }
        
        deletion_errors = []
        
        # 1. Delete all organization employees first
        for employee in organization_employees:
            employee_id = employee['userID']
            try:
                if user_repo.delete_user(employee_id):
                    cleanup_summary["organization_employees_deleted"] += 1
                    logger.info(f"Deleted employee {employee_id} during organization cleanup")
                
                # Clean up employee-related data
                try:
                    survey_repo.delete_survey(employee_id)
                    risk_repo.delete_risks_by_user(employee_id)
                    simulations_repo.delete_simulations_by_user(employee_id)
                except Exception as e:
                    logger.warning(f"Error cleaning up data for employee {employee_id}: {e}")
                    
            except Exception as e:
                logger.error(f"Error deleting employee {employee_id}: {e}")
                deletion_errors.append(f"Employee {employee_id}: {str(e)}")
        
        # 2. Delete admin's survey responses
        try:
            if survey_repo.delete_survey(admin_id):
                cleanup_summary["survey_responses_deleted"] = 1
            
            # Also clean up organization-wide survey data
            org_surveys = survey_repo.delete_surveys_by_organization(organization_id)
            cleanup_summary["survey_responses_deleted"] += org_surveys
            
        except Exception as e:
            logger.warning(f"Error deleting survey responses: {e}")
            deletion_errors.append(f"Survey cleanup: {str(e)}")
        
        # 3. Delete risk scores for organization
        try:
            org_risks = risk_repo.delete_risks_by_organization(organization_id)
            cleanup_summary["risk_scores_deleted"] = org_risks
        except Exception as e:
            logger.warning(f"Error deleting risk scores: {e}")
            deletion_errors.append(f"Risk scores cleanup: {str(e)}")
        
        # 4. Delete simulations for organization
        try:
            org_simulations = simulations_repo.delete_simulations_by_organization(organization_id)
            cleanup_summary["simulations_deleted"] = org_simulations
        except Exception as e:
            logger.warning(f"Error deleting simulations: {e}")
            deletion_errors.append(f"Simulations cleanup: {str(e)}")
        
        # 5. Delete admin account last
        try:
            if user_repo.delete_user(admin_id):
                cleanup_summary["admin_account_deleted"] = True
                logger.info(f"Successfully deleted admin account {admin_id}")
            else:
                deletion_errors.append("Admin account deletion failed")
        except Exception as e:
            logger.error(f"Error deleting admin account {admin_id}: {e}")
            deletion_errors.append(f"Admin account: {str(e)}")
        
        # 6. Mark organization data as deleted
        cleanup_summary["organization_data_deleted"] = True
        
        # Log comprehensive deletion audit
        try:
            audit_id = log_admin_deletion(
                admin_id=admin_id,
                organization_id=organization_id,
                deleted_counts={
                    "employees": cleanup_summary["organization_employees_deleted"],
                    "admin": 1 if cleanup_summary["admin_account_deleted"] else 0,
                    "surveys": cleanup_summary["survey_responses_deleted"],
                    "risks": cleanup_summary["risk_scores_deleted"],
                    "simulations": cleanup_summary["simulations_deleted"]
                },
                additional_data={
                    "admin_email": admin_email,
                    "admin_name": admin_name,
                    "cleanup_summary": cleanup_summary,
                    "deletion_errors": deletion_errors
                }
            )
            logger.info(f"Logged admin deletion audit: {audit_id}")
        except Exception as e:
            logger.error(f"Failed to log admin deletion audit: {e}")
            audit_id = None
        
        # Prepare response
        deletion_successful = cleanup_summary["admin_account_deleted"] and len(deletion_errors) == 0
        
        response_data = {
            "success": deletion_successful,
            "message": "Admin account and organization data deleted successfully" if deletion_successful 
                      else "Admin account deletion completed with some errors",
            "organization_id": organization_id,
            "cleanup_summary": cleanup_summary,
            "audit_id": audit_id
        }
        
        if deletion_errors:
            response_data["deletion_errors"] = deletion_errors
        
        response_status = status.HTTP_200_OK if deletion_successful else status.HTTP_207_MULTI_STATUS
        
        logger.info(f"Admin account deletion completed for {admin_id} - Organization {organization_id}")
        return Response(response_data, status=response_status)
        
    except Exception as e:
        logger.error(f"Unexpected error in delete_admin_account for admin {admin_id}: {e}")
        return Response({
            "error": "Admin account deletion failed",
            "message": "An unexpected error occurred during admin account deletion"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============================================================================
# DEPARTMENT AND ORGANIZATION MANAGEMENT ENDPOINTS
# ============================================================================

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def get_departments(request):
    """
    Get all departments for the current organization.
    Returns unique department names from users within the organization.
    """
    try:
        # Get organization ID from JWT token (stored in user_ctx by auth middleware)
        user_data = getattr(request, 'user_ctx', {})
        organization_id = user_data.get('organizationID')
        
        # If not in user_ctx, try to get it from JWT payload directly
        if not organization_id:
            # Get the JWT token and decode it to access organizationID
            auth_header = request.META.get("HTTP_AUTHORIZATION", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                from utils.jwt_service import decode_token
                payload = decode_token(token)
                if payload:
                    organization_id = payload.get('organizationID')
        
        if not organization_id:
            logger.error("Missing organization ID in JWT token")
            return Response({
                "error": "Organization context required",
                "message": "Valid organization ID not found in token"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get all users in this organization
        users_in_org = user_repo.getUsersByOrganization(organization_id)
        
        # Extract unique departments
        departments = set()
        for user in users_in_org:
            dept = user.get('department')
            if dept and dept.strip():
                departments.add(dept.strip())
        
        department_list = sorted(list(departments))
        
        logger.info(f"Retrieved {len(department_list)} departments for organization {organization_id}")
        
        return Response({
            "departments": [{"id": dept, "name": dept} for dept in department_list],
            "organization_id": organization_id,
            "total_departments": len(department_list)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error retrieving departments: {e}")
        return Response({
            "error": "Failed to retrieve departments",
            "message": "An error occurred while fetching department list"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

# ============================================================================
# DEPARTMENT USERS WITH RISK SCORES ENDPOINT
# ============================================================================

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def get_department_users(request, department_name):
    """
    Get all users in a specific department with their risk scores.
    """
    try:
        # Get organization ID from JWT token (stored in user_ctx by auth middleware)
        user_data = getattr(request, 'user_ctx', {})
        organization_id = user_data.get('organizationID')
        
        # If not in user_ctx, try to get it from JWT payload directly
        if not organization_id:
            # Get the JWT token and decode it to access organizationID
            auth_header = request.META.get("HTTP_AUTHORIZATION", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                from utils.jwt_service import decode_token
                payload = decode_token(token)
                if payload:
                    organization_id = payload.get('organizationID')
        
        if not organization_id:
            return Response({
                "error": "Organization context required",
                "message": "Valid organization ID not found in token"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get users in this department and organization
        all_users = user_repo.getUsersByOrganization(organization_id)
        department_users = [
            user for user in all_users 
            if user.get('department', '').strip().lower() == department_name.lower().strip()
        ]
        
        # Enhance users with risk score data
        enhanced_users = []
        for user in department_users:
            user_id = user.get('userID')
            
            # Get latest risk score for this user
            risk_score = user.get('risk_score', 0)
            
            # Determine risk level based on score
            if risk_score >= 70:
                risk_level = 'HIGH'
            elif risk_score >= 40:
                risk_level = 'MEDIUM'
            else:
                risk_level = 'LOW'
            
            enhanced_users.append({
                "user_id": user_id,
                "email": user.get('email'),
                "first_name": user.get('firstName', ''),
                "last_name": user.get('lastName', ''),
                "full_name": f"{user.get('firstName', '')} {user.get('lastName', '')}".strip(),
                "department": user.get('department'),
                "risk_score": risk_score,
                "risk_level": risk_level,
                "status": user.get('status', 'ACTIVE'),
                "last_login": user.get('lastLogin')
            })
        
        # Sort by risk score descending (high risk first)
        enhanced_users.sort(key=lambda x: x['risk_score'], reverse=True)
        
        logger.info(f"Retrieved {len(enhanced_users)} users for department {department_name} in organization {organization_id}")
        
        return Response({
            "users": enhanced_users,
            "department": department_name,
            "organization_id": organization_id,
            "total_users": len(enhanced_users),
            "risk_summary": {
                "high_risk": len([u for u in enhanced_users if u['risk_level'] == 'HIGH']),
                "medium_risk": len([u for u in enhanced_users if u['risk_level'] == 'MEDIUM']),
                "low_risk": len([u for u in enhanced_users if u['risk_level'] == 'LOW'])
            }
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error retrieving users for department {department_name}: {e}")
        return Response({
            "error": "Failed to retrieve department users",
            "message": "An error occurred while fetching users for the department"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
# ============================================================================
# ORGANIZATION INFO ENDPOINT
# ============================================================================

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def get_organization_risk_score(request):
    """
    Get latest organization risk score from organization_risk_scores collection
    """
    try:
        user_data = getattr(request, 'user_ctx', {})
        organization_id = user_data.get('organizationID')
        
        if not organization_id:
            auth_header = request.META.get("HTTP_AUTHORIZATION", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                from utils.jwt_service import decode_token
                payload = decode_token(token)
                if payload:
                    organization_id = payload.get('organizationID')
        
        if not organization_id:
            return Response({
                "error": "Organization context required"
            }, status=400)
        
        # Get latest organization risk score
        from database.models.mongoConnection import db
        latest_risk = db["organization_risk_scores"].find_one(
            {"organizationID": organization_id},
            sort=[("timestamp", -1)]
        )
        
        # If latest risk is 0 (employee average), use survey score instead
        if latest_risk and latest_risk.get('risk_score') == 0:
            survey_risk = db["organization_risk_scores"].find_one(
                {"organizationID": organization_id, "assessment_type": "INITIAL_SURVEY"},
                sort=[("timestamp", -1)]
            )
            if survey_risk:
                latest_risk = survey_risk
        
        if not latest_risk:
            return Response({
                "risk_score": 50,
                "risk_level": "MEDIUM",
                "assessment_type": "DEFAULT",
                "timestamp": None
            })
        
        return Response({
            "risk_score": latest_risk.get('risk_score', 50),
            "risk_level": latest_risk.get('risk_level', 'MEDIUM'),
            "assessment_type": latest_risk.get('assessment_type', 'UNKNOWN'),
            "timestamp": latest_risk.get('timestamp')
        })
        
    except Exception as e:
        logger.error(f"Error getting organization risk score: {e}")
        return Response({"error": "Failed to get risk score"}, status=500)

@api_view(['GET'])
@authentication_classes([CustomJWTAuthentication])
@permission_classes([IsAuthenticated])
@csrf_exempt
def get_organization_info(request):
    """
    Get organization information (name, industry) from the admin user's data.
    """
    try:
        # Get user data from JWT token (stored in user_ctx by auth middleware)
        user_data = getattr(request, 'user_ctx', {})
        organization_id = user_data.get('organizationID')
        user_id = user_data.get('userID') or user_data.get('user_id')
        
        # If not in user_ctx, try to get it from JWT payload directly
        if not organization_id or not user_id:
            # Get the JWT token and decode it to access organizationID and user_id
            auth_header = request.META.get("HTTP_AUTHORIZATION", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                from utils.jwt_service import decode_token
                payload = decode_token(token)
                if payload:
                    organization_id = organization_id or payload.get('organizationID')
                    user_id = user_id or payload.get('user_id')
        
        if not organization_id:
            return Response({
                "error": "Organization context required",
                "message": "Valid organization ID not found in token"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Find the admin user who created this organization
        admin_user = user_repo.getUserByID(user_id)
        if not admin_user:
            return Response({
                "error": "Admin user not found",
                "message": "Could not find admin user information"
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Try to get organization info from survey responses (from admin signup)
        survey_response = survey_repo.get_survey_by_user(user_id)
        
        organization_name = "CyberNest"  # Default name
        industry = "Technology"  # Default industry
        
        if survey_response:
            organization_name = survey_response.get('organizationName', organization_name)
            industry = survey_response.get('industry', industry)
        
        # Get departments for this organization
        users_in_org = user_repo.getUsersByOrganization(organization_id)
        departments = set()
        for user in users_in_org:
            dept = user.get('department')
            if dept and dept.strip():
                departments.add(dept.strip())
        
        department_list = sorted(list(departments))
        
        logger.info(f"Retrieved organization info for {organization_id}: {organization_name} ({industry})")
        
        return Response({
            "organization_id": organization_id,
            "organization_name": organization_name,
            "industry": industry,
            "departments": department_list,
            "created_by": admin_user.get('email'),
            "total_departments": len(department_list)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error retrieving organization info: {e}")
        return Response({
            "error": "Failed to retrieve organization information",
            "message": "An error occurred while fetching organization details"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ============================================================================
# MFA QR CODE GENERATION ENDPOINT
# ============================================================================

@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])  # Still AllowAny, but we verify token manually
def get_mfa_qr_code(request):
    """
    Generate QR code for MFA setup.
    Requires mfa_setup_token from login response.
    """
    try:
        # ✅ Get token from Authorization header
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header.startswith("Bearer "):
            return Response({
                "error": "Unauthorized",
                "message": "MFA setup token required"
            }, status=401)
        
        token = auth_header.split(" ")[1]
        
        # ✅ Verify it's a valid MFA_SETUP token
        from utils.jwt_service import decode_token
        payload = decode_token(token)
        
        if not payload or payload.get("role") != "MFA_SETUP":
            return Response({
                "error": "Invalid token",
                "message": "Please log in again to set up MFA"
            }, status=401)
        
        email = payload.get("email")
        user_id = payload.get("user_id")
        
        if not (email and user_id):
            return Response({
                "error": "Invalid token",
                "message": "Token missing required claims"
            }, status=401)
        
        try:
            # Check if TOTP already configured
            user = user_repo.get_user_by_email(email)
            if user and user.get("totp_configured"):
                return Response({
                    "message": "TOTP already configured",
                    "totp_configured": True
                }, status=200)
            
            # Generate our own TOTP secret and QR code
            import pyotp
            import qrcode
            import io
            import base64
            
            secret = pyotp.random_base32()
            
            totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
                name=email,
                issuer_name="CyberNest CTRP"
            )
            
            # Generate QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(totp_uri)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convert to base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            img_str = base64.b64encode(buffer.getvalue()).decode()
            
            # Store the secret temporarily in Django user record for verification
            user_repo.get_users_collection().update_one(
                {"userID": user_id},
                {"$set": {"pending_totp_secret": secret}}
            )
            
            return Response({
                "qr_code": f"data:image/png;base64,{img_str}",
                "secret": secret,
                "totp_configured": False,
                "instructions": [
                    "Download FreeOTP or Google Authenticator from your app store",
                    "Open the app and tap '+' or 'Add account'",
                    "Scan this QR code with your phone's camera",
                    "Enter the 6-digit code below to verify setup"
                ]
            }, status=200)
            
        except Exception as db_error:
            logger.error(f"Database error in get_mfa_qr_code: {db_error}")
            return Response({
                "error": "Failed to generate QR code",
                "message": str(db_error)
            }, status=500)
        
    except Exception as e:
        logger.error(f"Error in get_mfa_qr_code: {e}")
        return Response({
            "error": "Internal server error"
        }, status=500)


# ============================================================================
# MFA VERIFICATION ENDPOINT
# ============================================================================

@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def verify_mfa_setup(request):
    """
    Verify OTP and store the TOTP secret for the user in Django.
    Returns a full JWT token for immediate login after setup.
    """
    try:
        # Get token from Authorization header
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header.startswith("Bearer "):
            return Response({
                "error": "Unauthorized",
                "message": "MFA setup token required"
            }, status=401)
        
        token = auth_header.split(" ")[1]
        
        # Verify it's a valid MFA_SETUP token
        from utils.jwt_service import decode_token, create_token
        payload = decode_token(token)
        
        if not payload or payload.get("role") != "MFA_SETUP":
            return Response({
                "error": "Invalid token",
                "message": "Please log in again to set up MFA"
            }, status=401)
        
        email = payload.get("email")
        user_id = payload.get("user_id")
        
        otp = request.data.get("otp")
        secret = request.data.get("secret")
        
        if not (otp and secret):
            return Response({
                "error": "Missing parameters",
                "message": "OTP and secret are required"
            }, status=400)
        
        # Verify OTP against the secret
        import pyotp
        totp = pyotp.TOTP(secret)
        
        if not totp.verify(otp, valid_window=1):
            logger.warning(f"Invalid OTP provided for {email}")
            return Response({
                "error": "Invalid OTP",
                "message": "The code you entered is incorrect. Please try again."
            }, status=401)
        
        logger.info(f"✅ OTP verified successfully for {email}")
        
        # Get full user data
        user = user_repo.get_user_by_email(email)
        if not user:
            return Response({
                "error": "User not found"
            }, status=404)
        
        # Store the verified TOTP secret in Django user record
        try:
            user_repo.get_users_collection().update_one(
                {"userID": user_id},
                {
                    "$set": {
                        "totp_secret": secret,
                        "totp_configured": True
                    },
                    "$unset": {"pending_totp_secret": ""}
                }
            )
            
            logger.info(f"✅ TOTP secret stored for {email}")
            
            # ✅ Generate a FULL JWT token with actual user role for immediate login
            user_role = user.get("role")
            access_token = create_token(
                user_id=user_id,
                role=user_role,
                email=email,
                organizationID=user.get("organizationID")
            )
            
            # Update last login
            user_repo.update_lastLogin(user_id)
            
            return Response({
                "status": "SUCCESS",
                "message": "MFA setup completed successfully!",
                "totp_configured": True,
                "access_token": access_token,      # ✅ Add full JWT token
                "refresh_token": access_token,     # ✅ Add refresh token
                "userID": user_id,
                "email": email,
                "role": user_role                   # ✅ Add user role
            }, status=200)
            
        except Exception as store_error:
            logger.error(f"Error storing TOTP secret: {store_error}")
            return Response({
                "error": "Failed to save MFA configuration"
            }, status=500)
        
    except Exception as e:
        logger.error(f"Error in verify_mfa_setup: {e}")
        return Response({
            "error": "Internal server error"
        }, status=500)
    
# ============================================================================
# MFA RESET ENDPOINT
# ============================================================================

@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def reset_mfa(request):
    """
    Reset MFA/TOTP configuration for a user who has lost access to their authenticator.
    
    Security:
    - Requires email + password verification (same as login)
    - Clears existing TOTP secret
    - Issues new mfa_setup_token for reconfiguration
    - User must set up MFA again from scratch
    
    Use case: User lost phone, deleted FreeOTP, or needs to switch devices
    """
    try:
        email = request.data.get("email", "").lower().strip()
        password = request.data.get("password")
        
        # Validate input
        if not (email and password):
            return Response({
                "error": "Missing credentials",
                "message": "Email and password are required"
            }, status=400)
        
        # Get user
        user = user_repo.get_user_by_email(email)
        if not user:
            return Response({
                "error": "Invalid credentials"
            }, status=401)
        
        # Verify password
        if not verify_password(user["passwordHash"], password):
            return Response({
                "error": "Invalid credentials"
            }, status=401)
        
        user_id = user.get("userID") or str(user.get("_id"))
        user_role = user.get("role")
        
        # Check if MFA is actually configured
        if not user.get("totp_configured"):
            return Response({
                "error": "MFA not configured",
                "message": "Your account doesn't have MFA set up yet"
            }, status=400)
        
        logger.info(f"MFA reset requested for {email}")
        
        # Clear existing TOTP configuration
        try:
            user_repo.get_users_collection().update_one(
                {"userID": user_id},
                {
                    "$unset": {
                        "totp_secret": "",
                        "pending_totp_secret": ""
                    },
                    "$set": {
                        "totp_configured": False
                    }
                }
            )
            logger.info(f"✅ TOTP configuration cleared for {email}")
        except Exception as db_error:
            logger.error(f"Failed to clear TOTP config: {db_error}")
            return Response({
                "error": "Failed to reset MFA"
            }, status=500)
        
        # Generate new MFA setup token
        from utils.jwt_service import create_token
        mfa_setup_token = create_token(
            user_id=user_id,
            role="MFA_SETUP",
            email=email,
            organizationID=user.get("organizationID")
        )
        
        return Response({
            "status": "MFA_RESET_SUCCESS",
            "message": "MFA has been reset. Please set up your authenticator again.",
            "mfa_setup_token": mfa_setup_token,
            "userID": user_id,
            "email": email
        }, status=200)
        
    except Exception as e:
        logger.error(f"Unexpected error during MFA reset: {e}")
        return Response({
            "error": "Internal server error"
        }, status=500)