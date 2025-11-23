import re
import logging
import uuid
from rest_framework import serializers
from ml.survey_risk import INDUSTRY_RISK_MAPPING
from database.models.users import users as user_repo

logger = logging.getLogger(__name__)

# Generate industry choices by flattening the INDUSTRY_RISK_MAPPING
INDUSTRY_CHOICES = [
    (industry, industry) 
    for group in INDUSTRY_RISK_MAPPING.values() 
    for industry in group["industries"]
]

class UserRegisterSerializer(serializers.Serializer):
    userID = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    department = serializers.CharField(required=False, allow_blank=True)

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

class EmployeeDeletionSerializer(serializers.Serializer):
    """Serializer for employee deletion request validation"""
    
    employeeIDs = serializers.ListField(
        child=serializers.CharField(min_length=1, max_length=100),
        min_length=1,
        max_length=2000,  # Increased limit to handle larger batches
        help_text="List of employee IDs to delete"
    )
    
    def validate_employeeIDs(self, value):
        """Validate employee ID format and uniqueness"""
        if not value:
            raise serializers.ValidationError("At least one employee ID is required")
        
        # Remove duplicates while preserving order
        unique_ids = list(dict.fromkeys(value))
        
        # Validate each ID format (basic validation)
        for emp_id in unique_ids:
            if not emp_id or not emp_id.strip():
                raise serializers.ValidationError("Employee IDs cannot be empty")
            
            # Optional: Add specific ID format validation if needed
            # Example: if not re.match(r'^USR-[A-Z0-9]+$', emp_id):
            #     raise serializers.ValidationError(f"Invalid employee ID format: {emp_id}")
        
        return unique_ids

class AdminAccountDeletionSerializer(serializers.Serializer):
    """Serializer for admin account deletion confirmation"""
    
    confirmation = serializers.CharField(
        max_length=50,
        help_text="Confirmation text to verify deletion intent"
    )
    
    def validate_confirmation(self, value):
        """Validate that the confirmation text matches expected value"""
        expected_confirmation = "DELETE_MY_ACCOUNT"
        
        if value.strip().upper() != expected_confirmation:
            raise serializers.ValidationError(
                f"Confirmation text must be exactly '{expected_confirmation}'"
            )
        
        return value

class AdminSignupSerializer(serializers.Serializer):
    """Serializer for comprehensive admin signup with survey data"""
    
    # Organization Information
    organizationName = serializers.CharField(max_length=255, required=True)
    industryType = serializers.ChoiceField(
        choices=INDUSTRY_CHOICES,
        required=True,
        error_messages={
            'required': 'Industry type is required',
            'invalid_choice': 'Please select a valid industry type'
        }
    )
    numberOfEmployees = serializers.IntegerField(min_value=1, required=True)
    location = serializers.CharField(max_length=255, required=True)
    
    # Security Survey Data
    mfaUsage = serializers.ChoiceField(choices=['Yes', 'No'], required=False, default='No')
    trainingFrequency = serializers.CharField(max_length=100, required=True)
    dedicatedSecurityTeam = serializers.ChoiceField(
        choices=['Yes', 'No', 'Outsourced'], 
        required=True
    )
    securityTools = serializers.ListField(
        child=serializers.CharField(max_length=100, allow_blank=True),
        required=False,
        default=list,
        allow_empty=True
    )
    incidentLast12Months = serializers.ChoiceField(choices=['Yes', 'No'], required=True)
    
    # Admin Account Details
    adminFirstName = serializers.CharField(max_length=100, required=True)
    adminLastName = serializers.CharField(max_length=100, required=True)
    adminEmail = serializers.EmailField(required=True)
    username = serializers.CharField(max_length=50, required=True)
    password = serializers.CharField(write_only=True, min_length=8, required=True)
    confirmPassword = serializers.CharField(write_only=True, required=True)
    
    def validate_username(self, value):
        """Validate username format and uniqueness against users collection only"""
        if len(value) < 3:
            raise serializers.ValidationError("Username must be at least 3 characters long")
        if not value.replace('_', '').replace('-', '').isalnum():
            raise serializers.ValidationError("Username can only contain letters, numbers, hyphens, and underscores")
        
        # Check if username already exists in users collection only
        try:
            existing_user = user_repo.get_user_by_username(value.lower())
            if existing_user:
                raise serializers.ValidationError("This username is already taken")
        except serializers.ValidationError:
            # Re-raise validation errors to fail validation
            raise
        except Exception as e:
            # Log database connection issues for monitoring
            logger.warning(f"Database error during username uniqueness check: {str(e)}")
            # Continue validation - DB unique index will catch race conditions
        
        return value.lower()
    
    def validate_adminEmail(self, value):
        """Validate email format and uniqueness against users collection only"""
        email = value.lower().strip()
        
        # Check if email already exists in users collection only
        try:
            existing_user = user_repo.get_user_by_email(email)
            if existing_user:
                raise serializers.ValidationError("This email is already registered")
        except serializers.ValidationError:
            # Re-raise validation errors to fail validation
            raise
        except Exception as e:
            # Log database connection issues for monitoring
            logger.warning(f"Database error during email uniqueness check: {str(e)}")
            # Continue validation - DB unique index will catch race conditions
        
        return email
    
    def validate_securityTools(self, value):
        """Validate and sanitize security tools list"""
        if not isinstance(value, list):
            return []
        
        # Sanitize and deduplicate tools
        sanitized_tools = []
        for tool in value:
            if isinstance(tool, str) and tool.strip():
                clean_tool = tool.strip().lower()
                if clean_tool not in sanitized_tools:
                    sanitized_tools.append(clean_tool)
        
        return sanitized_tools
    
    def validate_adminFirstName(self, value):
        """Validate admin first name"""
        name = value.strip()
        if len(name) < 1:
            raise serializers.ValidationError("First name is required")
        if len(name) > 100:
            raise serializers.ValidationError("First name is too long (max 100 characters)")
        if not name.replace(' ', '').replace('-', '').replace("'", '').isalpha():
            raise serializers.ValidationError("First name can only contain letters, spaces, hyphens, and apostrophes")
        return name.title()
    
    def validate_adminLastName(self, value):
        """Validate admin last name"""
        name = value.strip()
        if len(name) < 1:
            raise serializers.ValidationError("Last name is required")
        if len(name) > 100:
            raise serializers.ValidationError("Last name is too long (max 100 characters)")
        if not name.replace(' ', '').replace('-', '').replace("'", '').isalpha():
            raise serializers.ValidationError("Last name can only contain letters, spaces, hyphens, and apostrophes")
        return name.title()
    
    def validate(self, data):
        """Cross-field validation"""
        # Check password confirmation
        if 'confirmPassword' in data and data.get('password') != data.get('confirmPassword'):
            raise serializers.ValidationError({
                'confirmPassword': 'Passwords do not match'
            })
        
        # Validate password strength using regex
        password = data.get('password', '')
        if not re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$', password):
            raise serializers.ValidationError({
                'password': 'Password must contain at least 8 characters, including uppercase, lowercase, and a number.'
            })
        
        # Validate organization name
        org_name = data.get('organizationName', '').strip()
        if len(org_name) < 2:
            raise serializers.ValidationError({
                'organizationName': 'Organization name must be at least 2 characters long'
            })
        
        # Industry validation is now handled by ChoiceField with flattened industries
        # Additional validation is redundant since ChoiceField enforces valid selections
        
        # Validate admin role enforcement (ensure this is always an admin signup)
        data['role'] = 'SECURITYADMIN'
        data['isAdmin'] = True
        
        # Generate unique organization ID for linking admin and survey data
        organization_id = f"ORG-{uuid.uuid4().hex[:10].upper()}"
        data['organizationID'] = organization_id
        
        # Clean up confirmPassword from data since we don't want to save it
        data.pop('confirmPassword', None)
        
        return data
