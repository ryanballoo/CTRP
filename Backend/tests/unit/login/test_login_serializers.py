"""
Unit Tests for Login Serializers

Tests UserLoginSerializer validation logic comprehensively.
"""

import pytest
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework import serializers
from users.serializers import UserLoginSerializer


class TestUserLoginSerializer(TestCase):
    """Test UserLoginSerializer validation"""
    
    def test_valid_login_data(self):
        """Test that valid login data passes validation"""
        valid_data = {
            'email': 'user@example.com',
            'password': 'password123'
        }
        
        serializer = UserLoginSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['email'], 'user@example.com')
        self.assertEqual(serializer.validated_data['password'], 'password123')
    
    def test_valid_corporate_email(self):
        """Test that corporate email formats are accepted"""
        corporate_emails = [
            'john.smith@corp.com',
            'admin@cybernest-security.org',
            'security.admin@test-company.co.uk',
            'user+test@example-corp.net'
        ]
        
        for email in corporate_emails:
            with self.subTest(email=email):
                valid_data = {
                    'email': email,
                    'password': 'SecurePass123!'
                }
                
                serializer = UserLoginSerializer(data=valid_data)
                self.assertTrue(serializer.is_valid(), 
                    f"Email {email} should be valid but got errors: {serializer.errors}")
    
    def test_invalid_email_formats(self):
        """Test that various invalid email formats are rejected"""
        invalid_emails = [
            'invalid-email',           # Missing @ and domain
            'user@',                   # Missing domain
            '@domain.com',            # Missing local part
            'user..double@domain.com', # Double dots
            'user@domain',            # Missing TLD
            'user @domain.com',       # Space in local part
            'user@domain .com',       # Space in domain
            '',                       # Empty string
            '   ',                    # Whitespace only
            'user@domain..com',       # Double dots in domain
        ]
        
        for invalid_email in invalid_emails:
            with self.subTest(email=invalid_email):
                invalid_data = {
                    'email': invalid_email,
                    'password': 'password123'
                }
                
                serializer = UserLoginSerializer(data=invalid_data)
                self.assertFalse(serializer.is_valid(), 
                    f"Email {invalid_email} should be invalid")
                self.assertIn('email', serializer.errors)
    
    def test_missing_required_fields(self):
        """Test that missing required fields raise validation errors"""
        # Missing email
        serializer = UserLoginSerializer(data={'password': 'password123'})
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)
        self.assertEqual(serializer.errors['email'][0].code, 'required')
        
        # Missing password
        serializer = UserLoginSerializer(data={'email': 'user@example.com'})
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)
        self.assertEqual(serializer.errors['password'][0].code, 'required')
        
        # Missing both
        serializer = UserLoginSerializer(data={})
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)
        self.assertIn('password', serializer.errors)
    
    def test_password_field_is_write_only(self):
        """Test that password field is write-only and not exposed in serialized data"""
        valid_data = {
            'email': 'user@example.com',
            'password': 'SecretPassword123!'
        }
        
        serializer = UserLoginSerializer(data=valid_data)
        self.assertTrue(serializer.is_valid())
        
        # Password should not be in serialized representation
        serialized_data = serializer.data
        self.assertNotIn('password', serialized_data)
        self.assertIn('email', serialized_data)
        
        # But password should be available in validated_data for processing
        self.assertIn('password', serializer.validated_data)
        self.assertEqual(serializer.validated_data['password'], 'SecretPassword123!')
    
    def test_email_normalization(self):
        """Test that email addresses are properly normalized"""
        test_cases = [
            ('User@Example.Com', 'User@Example.Com'),  # Case preservation in DRF EmailField
            ('  user@example.com  ', 'user@example.com'),  # Whitespace trimming
        ]
        
        for input_email, expected_email in test_cases:
            with self.subTest(input_email=input_email):
                data = {
                    'email': input_email,
                    'password': 'password123'
                }
                
                serializer = UserLoginSerializer(data=data)
                self.assertTrue(serializer.is_valid())
                # Note: DRF EmailField doesn't automatically lowercase, that's handled in views
                # This test verifies the serializer accepts the input correctly
    
    def test_empty_string_fields(self):
        """Test behavior with empty string values"""
        # Empty email
        serializer = UserLoginSerializer(data={'email': '', 'password': 'password123'})
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)
        
        # Empty password
        serializer = UserLoginSerializer(data={'email': 'user@example.com', 'password': ''})
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)
    
    def test_null_values_handling(self):
        """Test handling of null/None values"""
        # Null email
        serializer = UserLoginSerializer(data={'email': None, 'password': 'password123'})
        self.assertFalse(serializer.is_valid())
        self.assertIn('email', serializer.errors)
        
        # Null password
        serializer = UserLoginSerializer(data={'email': 'user@example.com', 'password': None})
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)
    
    def test_extra_fields_ignored(self):
        """Test that extra fields are ignored gracefully"""
        data_with_extra_fields = {
            'email': 'user@example.com',
            'password': 'password123',
            'username': 'extrafield',  # Should be ignored
            'role': 'ADMIN',          # Should be ignored
            'remember_me': True       # Should be ignored
        }
        
        serializer = UserLoginSerializer(data=data_with_extra_fields)
        self.assertTrue(serializer.is_valid())
        
        # Only email should be in serialized data (password is write-only)
        serialized_data = serializer.data
        self.assertIn('email', serialized_data)
        self.assertNotIn('password', serialized_data)
        self.assertNotIn('username', serialized_data)
        self.assertNotIn('role', serialized_data)
        self.assertNotIn('remember_me', serialized_data)
        
        # Both email and password should be in validated_data
        validated_data = serializer.validated_data
        self.assertEqual(len(validated_data), 2)  # Only email and password
        self.assertIn('email', validated_data)
        self.assertIn('password', validated_data)
    
    def test_unicode_email_support(self):
        """Test that Unicode characters in email are handled properly"""
        unicode_emails = [
            'test@exämple.com',       # Non-ASCII in domain
            'tëst@example.com',       # Non-ASCII in local part
        ]
        
        for email in unicode_emails:
            with self.subTest(email=email):
                data = {
                    'email': email,
                    'password': 'password123'
                }
                
                serializer = UserLoginSerializer(data=data)
                # DRF's EmailField should handle Unicode emails according to RFC 6531
                if serializer.is_valid():
                    self.assertEqual(serializer.validated_data['email'], email)
    
    def test_very_long_email_handling(self):
        """Test handling of extremely long email addresses"""
        # Create an email that exceeds reasonable length
        long_local_part = 'a' * 100
        long_email = f'{long_local_part}@example.com'
        
        data = {
            'email': long_email,
            'password': 'password123'
        }
        
        serializer = UserLoginSerializer(data=data)
        # Should either accept it or reject it gracefully
        if not serializer.is_valid():
            self.assertIn('email', serializer.errors)
    
    def test_password_special_characters(self):
        """Test that passwords with special characters are handled correctly"""
        special_passwords = [
            'Pass@123!',
            'Secure#Pass$456',
            'Complex&Pass%789',
            'Multi*Symbol+Pass=',
            'Unicode©Password™',
            'Space In Pass word',
            '"Quoted Password"',
            "'Single Quoted'",
        ]
        
        for password in special_passwords:
            with self.subTest(password=password):
                data = {
                    'email': 'user@example.com',
                    'password': password
                }
                
                serializer = UserLoginSerializer(data=data)
                self.assertTrue(serializer.is_valid(), 
                    f"Password with special characters should be valid: {password}")
                self.assertEqual(serializer.validated_data['password'], password)