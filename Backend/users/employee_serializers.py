# Backend/users/employee_serializers.py
"""
Employee Management Serializers

Dedicated serializers for employee management operations, separate from 
authentication serializers to maintain clear separation of concerns.
"""

from rest_framework import serializers
from datetime import datetime


class EmployeeListSerializer(serializers.Serializer):
    """
    Serializer for employee list display in admin dashboard
    
    Returns formatted employee data optimized for table display with:
    - Combined full name for display
    - Formatted creation date
    - Clean status representation
    - Department information
    """
    
    # Core identification
    id = serializers.CharField(source='_id', read_only=True)
    userID = serializers.CharField(read_only=True)
    
    # Personal information
    firstName = serializers.CharField(read_only=True)
    lastName = serializers.CharField(read_only=True)
    fullName = serializers.SerializerMethodField()
    email = serializers.EmailField(read_only=True)
    
    # Organization information
    department = serializers.CharField(read_only=True)
    role = serializers.CharField(read_only=True)
    
    # Account information
    status = serializers.CharField(read_only=True)
    accountCreation = serializers.DateTimeField(read_only=True)
    dateCreated = serializers.SerializerMethodField()
    lastLogin = serializers.DateTimeField(read_only=True, allow_null=True)
    
    # Risk information (optional for future use)
    individualRisk = serializers.FloatField(read_only=True, allow_null=True)
    
    def get_fullName(self, obj):
        """Combine first and last name for display"""
        first_name = obj.get('firstName', '').strip()
        last_name = obj.get('lastName', '').strip()
        
        if first_name and last_name:
            return f"{first_name} {last_name}"
        elif first_name:
            return first_name
        elif last_name:
            return last_name
        else:
            # Fallback to email username if no name available
            email = obj.get('email', '')
            return email.split('@')[0] if email else 'Unknown'
    
    def get_dateCreated(self, obj):
        """Format account creation date for display"""
        creation_date = obj.get('accountCreation')
        if creation_date:
            if isinstance(creation_date, str):
                try:
                    creation_date = datetime.fromisoformat(creation_date.replace('Z', '+00:00'))
                except:
                    return creation_date
            
            if isinstance(creation_date, datetime):
                return creation_date.strftime('%Y-%m-%d')
        
        return 'Unknown'


class EmployeeDetailSerializer(serializers.Serializer):
    """
    Detailed employee serializer for individual employee view
    
    Provides comprehensive employee information for detailed views
    or employee profile management (future enhancement)
    """
    
    # Core identification
    id = serializers.CharField(source='_id', read_only=True)
    userID = serializers.CharField(read_only=True)
    
    # Personal information
    firstName = serializers.CharField(read_only=True)
    lastName = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    username = serializers.CharField(read_only=True)
    
    # Organization information
    department = serializers.CharField(read_only=True)
    role = serializers.CharField(read_only=True)
    organizationID = serializers.CharField(read_only=True, allow_null=True)
    
    # Account information
    status = serializers.CharField(read_only=True)
    accountCreation = serializers.DateTimeField(read_only=True)
    lastLogin = serializers.DateTimeField(read_only=True, allow_null=True)
    
    # Risk information
    individualRisk = serializers.FloatField(read_only=True, allow_null=True)
    
    # Admin information (who created this employee)
    createdByAdmin = serializers.CharField(read_only=True, allow_null=True)


class EmployeeActionSerializer(serializers.Serializer):
    """
    Serializer for employee account actions (deactivate, reactivate, etc.)
    
    Future enhancement for employee account management actions
    """
    
    userID = serializers.CharField(required=True)
    action = serializers.ChoiceField(
        choices=[
            ('deactivate', 'Deactivate Account'),
            ('reactivate', 'Reactivate Account'),
            ('reset_password', 'Reset Password'),
            ('update_department', 'Update Department')
        ],
        required=True
    )
    
    # Optional fields for specific actions
    newDepartment = serializers.CharField(required=False, allow_null=True)
    reason = serializers.CharField(required=False, allow_null=True)
    
    def validate(self, data):
        """Validate action-specific requirements"""
        action = data.get('action')
        
        if action == 'update_department':
            if not data.get('newDepartment'):
                raise serializers.ValidationError({
                    'newDepartment': 'New department is required for department update action'
                })
        
        return data