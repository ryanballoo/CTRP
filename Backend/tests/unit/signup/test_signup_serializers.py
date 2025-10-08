"""
Unit Tests for Signup Serializers

Tests AdminSignupSerializer validation logic and sanitization.
"""

import pytest
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework import serializers
from users.serializers import AdminSignupSerializer


class TestAdminSignupSerializer(TestCase):
    """Test AdminSignupSerializer validation and sanitization"""
    
    def setUp(self):
        """Set up valid test data"""
        self.valid_data = {
            'organizationName': 'Test Corp',
            'industryType': 'Technology',
            'numberOfEmployees': 100,
            'location': 'New York',
            'mfaUsage': 'Yes',
            'trainingFrequency': 'quarterly',
            'dedicatedSecurityTeam': 'Yes',
            'securityTools': ['antivirus', 'firewall', 'backup'],
            'incidentLast12Months': 'No',
            'adminFirstName': 'John',
            'adminLastName': 'Smith',
            'adminEmail': 'john.smith@testcorp.com',
            'username': 'johnsmith',
            'password': 'SecurePass123!',
            'confirmPassword': 'SecurePass123!'
        }
    
    def test_valid_data_passes_validation(self):
        """Test that valid data passes all validation"""
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
            
            mock_email_check.return_value = None  # No existing user
            mock_username_check.return_value = None  # No existing user
            
            serializer = AdminSignupSerializer(data=self.valid_data)
            self.assertTrue(serializer.is_valid())
            
            validated_data = serializer.validated_data
            self.assertEqual(validated_data['role'], 'SECURITYADMIN')
            self.assertTrue(validated_data['isAdmin'])
            self.assertNotIn('confirmPassword', validated_data)
            
            # Validate organizationId is automatically generated
            self.assertIn('organizationID', validated_data)
            organization_id = validated_data['organizationID']
            self.assertTrue(organization_id.startswith('ORG-'))
            self.assertEqual(len(organization_id), 14)  # ORG- prefix + 10 char UUID
            
    def test_organization_id_generation_is_unique(self):
        """Test that organizationId generation produces unique values for different signups"""
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
            
            mock_email_check.return_value = None
            mock_username_check.return_value = None
            
            # Create two serializers with identical data
            serializer1 = AdminSignupSerializer(data=self.valid_data)
            serializer2 = AdminSignupSerializer(data=self.valid_data)
            
            self.assertTrue(serializer1.is_valid())
            self.assertTrue(serializer2.is_valid())
            
            org_id_1 = serializer1.validated_data['organizationID']
            org_id_2 = serializer2.validated_data['organizationID']
            
            # Organization IDs should be different for different signups
            self.assertNotEqual(org_id_1, org_id_2)
            self.assertTrue(org_id_1.startswith('ORG-'))
            self.assertTrue(org_id_2.startswith('ORG-'))
    
    def test_password_mismatch_raises_validation_error(self):
        """Test that mismatched passwords raise validation error"""
        invalid_data = self.valid_data.copy()
        invalid_data['confirmPassword'] = 'DifferentPassword123!'
        
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
            
            mock_email_check.return_value = None
            mock_username_check.return_value = None
            
            serializer = AdminSignupSerializer(data=invalid_data)
            self.assertFalse(serializer.is_valid())
            self.assertIn('confirmPassword', serializer.errors)
            self.assertEqual(serializer.errors['confirmPassword'][0], 'Passwords do not match')
    
    def test_weak_password_raises_validation_error(self):
        """Test that weak passwords (missing uppercase/number) raise validation error"""
        test_cases = [
            ('weakpassword', 'No uppercase or number'),
            ('WEAKPASSWORD', 'No lowercase or number'), 
            ('WeakPassword', 'No number'),
            ('weak123', 'No uppercase'),
            ('WEAK123', 'No lowercase'),
            ('Wk1', 'Too short')
        ]
        
        for weak_password, description in test_cases:
            with self.subTest(password=weak_password, description=description):
                invalid_data = self.valid_data.copy()
                invalid_data['password'] = weak_password
                invalid_data['confirmPassword'] = weak_password
                
                with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
                     patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
                    
                    mock_email_check.return_value = None
                    mock_username_check.return_value = None
                    
                    serializer = AdminSignupSerializer(data=invalid_data)
                    self.assertFalse(serializer.is_valid())
                    self.assertIn('password', serializer.errors)
    
    def test_duplicate_email_raises_validation_error(self):
        """Test that duplicate email raises validation error"""
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
            
            # Mock existing user with same email
            mock_email_check.return_value = {'email': 'john.smith@testcorp.com', 'userID': 'USR-123'}
            mock_username_check.return_value = None
            
            serializer = AdminSignupSerializer(data=self.valid_data)
            self.assertFalse(serializer.is_valid())
            self.assertIn('adminEmail', serializer.errors)
            self.assertEqual(serializer.errors['adminEmail'][0], 'This email is already registered')
    
    def test_duplicate_username_raises_validation_error(self):
        """Test that duplicate username raises validation error"""
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
            
            mock_email_check.return_value = None
            # Mock existing user with same username
            mock_username_check.return_value = {'username': 'johnsmith', 'userID': 'USR-123'}
            
            serializer = AdminSignupSerializer(data=self.valid_data)
            self.assertFalse(serializer.is_valid())
            self.assertIn('username', serializer.errors)
            self.assertEqual(serializer.errors['username'][0], 'This username is already taken')
    
    def test_invalid_industry_type_raises_validation_error(self):
        """Test that invalid industry type raises validation error"""
        invalid_data = self.valid_data.copy()
        invalid_data['industryType'] = 'InvalidIndustry'
        
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
            
            mock_email_check.return_value = None
            mock_username_check.return_value = None
            
            serializer = AdminSignupSerializer(data=invalid_data)
            self.assertFalse(serializer.is_valid())
            self.assertIn('industryType', serializer.errors)
    
    def test_security_tools_sanitization_and_deduplication(self):
        """Test that security tools are properly sanitized and deduplicated"""
        test_data = self.valid_data.copy()
        test_data['securityTools'] = [
            'Antivirus',
            'FIREWALL',
            '  backup  ',
            'antivirus',  # Duplicate
            'Firewall',  # Duplicate (case insensitive)
            '   ',  # Whitespace only (will be filtered out)
            'endpoint-protection'
        ]
        
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
            
            mock_email_check.return_value = None
            mock_username_check.return_value = None
            
            serializer = AdminSignupSerializer(data=test_data)
            self.assertTrue(serializer.is_valid())
            
            sanitized_tools = serializer.validated_data['securityTools']
            expected_tools = ['antivirus', 'firewall', 'backup', 'endpoint-protection']
            
            self.assertEqual(len(sanitized_tools), len(expected_tools))
            for tool in expected_tools:
                self.assertIn(tool, sanitized_tools)
    
    def test_name_validation_and_capitalization(self):
        """Test first name and last name validation and title case conversion"""
        test_cases = [
            ('john', 'John'),  # Lowercase to title case
            ('SMITH', 'Smith'),  # Uppercase to title case
            ('mary-jane', 'Mary-Jane'),  # Hyphenated names
            ("o'connor", "O'Connor"),  # Apostrophes
            ('jean paul', 'Jean Paul'),  # Spaces
        ]
        
        for input_name, expected_name in test_cases:
            with self.subTest(input_name=input_name):
                test_data = self.valid_data.copy()
                test_data['adminFirstName'] = input_name
                test_data['adminLastName'] = input_name
                
                with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
                     patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
                    
                    mock_email_check.return_value = None
                    mock_username_check.return_value = None
                    
                    serializer = AdminSignupSerializer(data=test_data)
                    self.assertTrue(serializer.is_valid())
                    
                    self.assertEqual(serializer.validated_data['adminFirstName'], expected_name)
                    self.assertEqual(serializer.validated_data['adminLastName'], expected_name)
    
    def test_invalid_name_characters_raise_validation_error(self):
        """Test that names with invalid characters raise validation errors"""
        invalid_names = ['john123', 'smith@', 'name_with_underscore', 'name.with.dots']
        
        for invalid_name in invalid_names:
            with self.subTest(invalid_name=invalid_name):
                test_data = self.valid_data.copy()
                test_data['adminFirstName'] = invalid_name
                
                with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
                     patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
                    
                    mock_email_check.return_value = None
                    mock_username_check.return_value = None
                    
                    serializer = AdminSignupSerializer(data=test_data)
                    self.assertFalse(serializer.is_valid())
                    self.assertIn('adminFirstName', serializer.errors)
    
    def test_username_validation(self):
        """Test username format validation"""
        # Valid usernames
        valid_usernames = ['john123', 'mary_smith', 'user-name', 'admin99']
        
        for username in valid_usernames:
            with self.subTest(username=username):
                test_data = self.valid_data.copy()
                test_data['username'] = username
                test_data['adminEmail'] = f'{username}@test.com'  # Unique email
                
                with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
                     patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
                    
                    mock_email_check.return_value = None
                    mock_username_check.return_value = None
                    
                    serializer = AdminSignupSerializer(data=test_data)
                    self.assertTrue(serializer.is_valid())
                    # Username should be converted to lowercase
                    self.assertEqual(serializer.validated_data['username'], username.lower())
        
        # Invalid usernames
        invalid_usernames = ['ab', 'user@name', 'user name', 'user.name']
        
        for username in invalid_usernames:
            with self.subTest(username=username):
                test_data = self.valid_data.copy()
                test_data['username'] = username
                
                with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
                     patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
                    
                    mock_email_check.return_value = None
                    mock_username_check.return_value = None
                    
                    serializer = AdminSignupSerializer(data=test_data)
                    self.assertFalse(serializer.is_valid())
                    self.assertIn('username', serializer.errors)
    
    def test_database_error_handling_during_validation(self):
        """Test that database errors during validation are handled gracefully"""
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check, \
             patch('users.serializers.logger') as mock_logger:
            
            # Mock database error
            mock_email_check.side_effect = Exception("Database connection error")
            mock_username_check.side_effect = Exception("Database connection error")
            
            serializer = AdminSignupSerializer(data=self.valid_data)
            # Should still pass validation despite database errors
            self.assertTrue(serializer.is_valid())
            
            # Should log the errors
            self.assertEqual(mock_logger.warning.call_count, 2)

    def test_organization_id_format_validation(self):
        """Test that generated organizationId follows the correct format"""
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
            
            mock_email_check.return_value = None
            mock_username_check.return_value = None
            
            serializer = AdminSignupSerializer(data=self.valid_data)
            self.assertTrue(serializer.is_valid())
            
            organization_id = serializer.validated_data['organizationID']
            
            # Test format: ORG-XXXXXXXXXX (prefix + 10 uppercase hex characters)
            self.assertRegex(
                organization_id, 
                r'^ORG-[A-F0-9]{10}$',
                f"Organization ID '{organization_id}' does not match expected format ORG-XXXXXXXXXX"
            )
            
    def test_organization_id_presence_in_validated_data(self):
        """Test that organizationId is always present in validated data after successful validation"""
        with patch('users.serializers.user_repo.get_user_by_email') as mock_email_check, \
             patch('users.serializers.user_repo.get_user_by_username') as mock_username_check:
            
            mock_email_check.return_value = None
            mock_username_check.return_value = None
            
            serializer = AdminSignupSerializer(data=self.valid_data)
            self.assertTrue(serializer.is_valid())
            
            validated_data = serializer.validated_data
            
            # organizationId should always be present
            self.assertIn('organizationID', validated_data)
            
            # organizationId should be a non-empty string
            org_id = validated_data['organizationID']
            self.assertIsInstance(org_id, str)
            self.assertGreater(len(org_id), 0)
            
            # Should not be in the original data (auto-generated)
            self.assertNotIn('organizationID', self.valid_data)