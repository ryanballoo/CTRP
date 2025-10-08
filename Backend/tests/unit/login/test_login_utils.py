"""
Unit Tests for Login Utilities

Tests password verification and JWT token functionality used in login flow.
"""

import pytest
import datetime
import jwt
from unittest.mock import patch, MagicMock
from django.test import TestCase
from django.conf import settings
from utils.security import hash_password, verify_password
from utils.jwt_service import create_token, decode_token


class TestPasswordVerification(TestCase):
    """Test password hashing and verification utilities"""
    
    def test_verify_password_with_correct_password(self):
        """Test that verify_password returns True for correct password"""
        password = "SecurePass123!"
        password_hash = hash_password(password)
        
        result = verify_password(password_hash, password)
        self.assertTrue(result)
    
    def test_verify_password_with_incorrect_password(self):
        """Test that verify_password returns False for incorrect password"""
        password = "SecurePass123!"
        wrong_password = "WrongPassword456!"
        password_hash = hash_password(password)
        
        result = verify_password(password_hash, wrong_password)
        self.assertFalse(result)
    
    def test_verify_password_with_none_password(self):
        """Test that verify_password returns False for None password"""
        password_hash = hash_password("SecurePass123!")
        
        result = verify_password(password_hash, None)
        self.assertFalse(result)
    
    def test_verify_password_with_empty_password(self):
        """Test that verify_password returns False for empty password"""
        password_hash = hash_password("SecurePass123!")
        
        result = verify_password(password_hash, "")
        self.assertFalse(result)
    
    def test_verify_password_with_invalid_hash(self):
        """Test that verify_password handles invalid hash gracefully"""
        invalid_hash = "invalid_hash_string"
        password = "SecurePass123!"
        
        result = verify_password(invalid_hash, password)
        self.assertFalse(result)


class TestJWTTokenCreation(TestCase):
    """Test JWT token creation and decoding utilities"""
    
    def test_create_token_with_valid_data(self):
        """Test that create_token generates valid JWT with correct payload"""
        user_id = "USR-TEST123456"
        role = "SECURITYADMIN"
        email = "john.smith@testcorp.com"
        
        token = create_token(user_id=user_id, role=role, email=email)
        
        # Verify token is not empty
        self.assertIsNotNone(token)
        self.assertNotEqual(token, "")
        
        # Decode and verify payload
        decoded = decode_token(token)
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded["user_id"], user_id)
        self.assertEqual(decoded["userID"], user_id)  # Backward compatibility
        self.assertEqual(decoded["role"], role)
        self.assertEqual(decoded["email"], email)
        
        # Verify expiration and issued at timestamps
        self.assertIn("exp", decoded)
        self.assertIn("iat", decoded)
        self.assertGreater(decoded["exp"], decoded["iat"])
    
    def test_create_token_without_email(self):
        """Test that create_token works without optional email parameter"""
        user_id = "USR-TEST123456"
        role = "EMPLOYEE"
        
        token = create_token(user_id=user_id, role=role)
        
        decoded = decode_token(token)
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded["user_id"], user_id)
        self.assertEqual(decoded["role"], role)
        self.assertNotIn("email", decoded)
    
    def test_create_token_with_custom_expiration(self):
        """Test that create_token respects custom expiration hours"""
        user_id = "USR-TEST123456"
        role = "SECURITYADMIN"
        expires_hours = 24
        
        # Get timestamp before creating token
        before_creation = datetime.datetime.utcnow()
        
        token = create_token(user_id=user_id, role=role, expires_hours=expires_hours)
        decoded = decode_token(token)
        
        # Calculate expected expiration
        expected_exp = before_creation + datetime.timedelta(hours=expires_hours)
        actual_exp = datetime.datetime.utcfromtimestamp(decoded["exp"])
        
        # Allow for small time difference (up to 5 seconds)
        time_difference = abs((actual_exp - expected_exp).total_seconds())
        self.assertLess(time_difference, 5)
    
    def test_decode_token_with_valid_token(self):
        """Test that decode_token correctly decodes valid JWT"""
        user_id = "USR-TEST123456"
        role = "SECURITYADMIN"
        email = "admin@testcorp.com"
        
        token = create_token(user_id=user_id, role=role, email=email)
        decoded = decode_token(token)
        
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded["user_id"], user_id)
        self.assertEqual(decoded["role"], role)
        self.assertEqual(decoded["email"], email)
    
    def test_decode_token_with_invalid_token(self):
        """Test that decode_token returns None for invalid token"""
        invalid_token = "invalid.jwt.token"
        
        decoded = decode_token(invalid_token)
        self.assertIsNone(decoded)
    
    def test_decode_token_with_expired_token(self):
        """Test that decode_token returns None for expired token"""
        user_id = "USR-TEST123456"
        role = "SECURITYADMIN"
        
        # Create token with very short expiration (expired immediately)
        past_time = datetime.datetime.utcnow() - datetime.timedelta(hours=2)
        
        # Create a token manually with past expiration
        import jwt
        from django.conf import settings
        payload = {
            "user_id": user_id,
            "userID": user_id,
            "role": role,
            "exp": past_time,  # Already expired
            "iat": past_time - datetime.timedelta(minutes=1)
        }
        expired_token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
        
        # Try to decode expired token
        decoded = decode_token(expired_token)
        self.assertIsNone(decoded)
    
    def test_token_structure_matches_expected_format(self):
        """Test that JWT token has expected structure and algorithm"""
        user_id = "USR-TEST123456"
        role = "SECURITYADMIN"
        email = "test@example.com"
        
        token = create_token(user_id=user_id, role=role, email=email)
        
        # Verify token format (should have 3 parts separated by dots)
        parts = token.split('.')
        self.assertEqual(len(parts), 3)
        
        # Verify we can decode header to check algorithm
        header = jwt.get_unverified_header(token)
        self.assertEqual(header["alg"], "HS256")
        self.assertEqual(header["typ"], "JWT")
    
    def test_token_uses_correct_secret(self):
        """Test that token is signed with Django SECRET_KEY"""
        user_id = "USR-TEST123456"
        role = "SECURITYADMIN"
        
        token = create_token(user_id=user_id, role=role)
        
        # Try decoding with Django's SECRET_KEY
        try:
            decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            self.assertEqual(decoded["user_id"], user_id)
        except jwt.InvalidTokenError:
            self.fail("Token should be decodable with Django SECRET_KEY")
    
    def test_multiple_tokens_are_unique(self):
        """Test that multiple tokens for same user are unique (due to iat)"""
        user_id = "USR-TEST123456"
        role = "SECURITYADMIN"
        
        # Create tokens with different times to ensure uniqueness
        token1 = create_token(user_id=user_id, role=role)
        
        # Use a longer delay to ensure different timestamp
        import time
        time.sleep(1.1)  # Sleep for more than 1 second to guarantee different iat
        
        token2 = create_token(user_id=user_id, role=role)
        
        self.assertNotEqual(token1, token2)
        
        # But both should decode to same user data (except timestamps)
        decoded1 = decode_token(token1)
        decoded2 = decode_token(token2)
        
        self.assertEqual(decoded1["user_id"], decoded2["user_id"])
        self.assertEqual(decoded1["role"], decoded2["role"])
        self.assertNotEqual(decoded1["iat"], decoded2["iat"])

    def test_jwt_token_handles_users_with_organization_id(self):
        """Test that JWT tokens work correctly for users with organizationId (organizational context)"""
        # Simulate a user who has organizationId in their profile
        user_id = "USR-ORG123456"  # User from organization
        role = "SECURITYADMIN"
        email = "admin@orgcorp.com"
        
        # JWT service doesn't directly include organizationId in token payload,
        # but should work with organizationId-enabled users
        token = create_token(user_id=user_id, role=role, email=email)
        decoded = decode_token(token)
        
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded["user_id"], user_id)
        self.assertEqual(decoded["userID"], user_id)  # Backward compatibility field
        self.assertEqual(decoded["role"], role)
        self.assertEqual(decoded["email"], email)
        
        # JWT token structure should remain consistent regardless of user's organizationId status
        required_fields = ["user_id", "userID", "role", "exp", "iat"]
        for field in required_fields:
            self.assertIn(field, decoded, f"Required field '{field}' missing from JWT payload")
            
        # Verify token can be decoded multiple times consistently
        decoded_again = decode_token(token)
        self.assertEqual(decoded, decoded_again)