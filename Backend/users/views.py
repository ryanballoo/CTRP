# Backend/users/views.py
from rest_framework.decorators import api_view, permission_classes, authentication_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FileUploadParser
from django.views.decorators.csrf import csrf_exempt
from users.serializers import UserRegisterSerializer, UserLoginSerializer, AdminSignupSerializer
from database.models.users import users as user_repo
from database.models.survey_responses import survey_responses as survey_repo
from database.models.risk_scores import risk_scores as risk_repo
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

# ----------------- LOGIN -----------------
@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    try:
        # Check for JSON parsing errors by accessing request.data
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
                raise  # Re-raise other exceptions
        
        serializer = UserLoginSerializer(data=request_data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        email = data["email"].lower().strip()

        user = user_repo.get_user_by_email(email)
        
        # Check if user exists and has password hash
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

        # ✅ Create JWT token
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

# ----------------- ADMIN SIGNUP WITH SURVEY -----------------
@csrf_exempt
@api_view(["POST"])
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
        
        # Serializer has already validated uniqueness - trust the validation
        # DB unique indexes provide final guardrail against race conditions
        
        # Generate unique IDs
        user_id = f"USR-{uuid.uuid4().hex[:12].upper()}"
        risk_id = f"RISK-{uuid.uuid4().hex[:12].upper()}"
        
        # 🆔 Extract organization ID generated by serializer
        organization_id = data.get('organizationID')
        logger.info(f"Creating admin with organization ID: {organization_id}")
        
        # Hash password
        password_hash = hash_password(data["password"])
        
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
                individualRisk=risk_assessment['risk_score'],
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
        
        # Store initial risk score
        logger.info(f"Storing initial risk assessment for user: {user_id}")
        try:
            risk_object_id = risk_repo.create_risk_score(
                riskID=risk_id,
                userID=user_id,
                simulationID="SURVEY-INITIAL",  # Special simulation ID for survey-based risk
                department=f"{data['organizationName']} - Security",
                score=risk_assessment['risk_score'],
                riskLevel=risk_assessment['risk_level'],
                flagged=risk_assessment['risk_level'] == 'HIGH'
            )
            logger.info(f"Risk score stored successfully with ID: {risk_id}")
        except Exception as e:
            logger.error(f"Failed to store risk score: {e}")
            # Don't fail the entire signup if risk score storage fails
            risk_object_id = None
        
        # Generate JWT token for immediate login
        token = create_token(user_id=user_id, role="SECURITYADMIN")
        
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


# ----------------- EMPLOYEE CSV IMPORT -----------------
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
        
        # Validate required headers
        required_headers = ['firstName', 'lastName', 'email', 'department']
        optional_headers = ['username', 'password']
        
        if not all(header in csv_reader.fieldnames for header in required_headers):
            return Response({
                "error": "Missing required CSV headers",
                "message": f"Required headers: {', '.join(required_headers)}. Optional: {', '.join(optional_headers)}"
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
                # Extract and validate data
                first_name = row['firstName'].strip()
                last_name = row['lastName'].strip()
                email = row['email'].strip().lower()
                department = row['department'].strip()
                # Updated username generation: firstname.lastname (without "emp_" prefix)
                username = (row.get('username', '').strip() or f"{first_name.lower()}.{last_name.lower()}").lower()
                password = row.get('password', '').strip() or generate_secure_password()
                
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
                        "individualRisk": 0.0,  # Baseline risk for employees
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


# ----------------- EMPLOYEE MANAGEMENT -----------------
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
    if not hasattr(request.user, 'role') or request.user.role != 'SECURITYADMIN':
        return Response({
            "error": "Insufficient permissions",
            "message": "Only SECURITYADMIN users can access employee data"
        }, status=status.HTTP_403_FORBIDDEN)
    
    try:
        # Get admin's organizationID for filtering
        admin_user = request.user
        admin_id = admin_user.user_id
        
        # First, get admin's organizationID from user record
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
                admin_survey = survey_repo.get_survey_response_by_user_id(admin_id)
                if admin_survey:
                    organization_id = admin_survey.get('organizationID')
                    if not organization_id:
                        # Legacy fallback using MongoDB _id
                        organization_id = str(admin_survey.get('_id'))
                        logger.warning(f"Using legacy organization ID for admin {admin_id}")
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
                "individualRisk": 1,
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