"""
Unit Tests for Utility Functions

Tests password hashing/verification and JWT token creation/validation.
"""

import pytest
import jwt
from datetime import datetime, timedelta
from django.test import TestCase
from django.conf import settings
from utils.security import hash_password, verify_password, needs_rehash
from utils.jwt_service import create_token, decode_token


class TestPasswordUtils(TestCase):
    """Test password hashing and verification utilities"""
    
    def test_hash_password_returns_hash(self):
        """Test that hash_password returns a non-empty hash"""
        password = "TestPassword123!"
        hashed = hash_password(password)
        
        self.assertIsInstance(hashed, str)
        self.assertGreater(len(hashed), 0)
        self.assertNotEqual(password, hashed)
        self.assertTrue(hashed.startswith('$argon2'))  # Argon2 hash format
    
    def test_verify_password_round_trip(self):
        """Test that password hashing and verification work together"""
        password = "TestPassword123!"
        hashed = hash_password(password)
        
        # Correct password should verify
        self.assertTrue(verify_password(hashed, password))
        
        # Incorrect password should not verify
        self.assertFalse(verify_password(hashed, "WrongPassword123!"))
        self.assertFalse(verify_password(hashed, "testpassword123!"))  # Case sensitive
        self.assertFalse(verify_password(hashed, "TestPassword123"))   # Missing character
    
    def test_different_passwords_produce_different_hashes(self):
        """Test that different passwords produce different hashes"""
        password1 = "Password1!"
        password2 = "Password2!"
        
        hash1 = hash_password(password1)
        hash2 = hash_password(password2)
        
        self.assertNotEqual(hash1, hash2)
    
    def test_same_password_produces_different_hashes(self):
        """Test that hashing the same password twice produces different hashes (salt)"""
        password = "TestPassword123!"
        
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        
        # Hashes should be different due to salt
        self.assertNotEqual(hash1, hash2)
        
        # But both should verify correctly
        self.assertTrue(verify_password(hash1, password))
        self.assertTrue(verify_password(hash2, password))
    
    def test_verify_password_handles_invalid_hash(self):
        """Test that verify_password handles invalid hash gracefully"""
        password = "TestPassword123!"
        
        # Test with completely invalid hashes
        invalid_hashes = [
            "",
            "not_a_hash",
            "invalid_hash_format",
            None,
            123
        ]
        
        for invalid_hash in invalid_hashes:
            if invalid_hash is not None:
                self.assertFalse(verify_password(str(invalid_hash), password))
    
    def test_verify_password_handles_empty_password(self):
        """Test that verify_password handles empty password gracefully"""
        password = "TestPassword123!"
        hashed = hash_password(password)
        
        # Empty password should not verify
        self.assertFalse(verify_password(hashed, ""))
        self.assertFalse(verify_password(hashed, None))
    
    def test_needs_rehash_functionality(self):
        """Test needs_rehash function works correctly"""
        password = "TestPassword123!"
        hashed = hash_password(password)
        
        # Fresh hash should not need rehashing
        needs_rehash_result = needs_rehash(hashed)
        self.assertIsInstance(needs_rehash_result, bool)


class TestJWTService(TestCase):
    """Test JWT token creation and validation utilities"""
    
    def test_create_token_returns_valid_jwt(self):
        """Test that create_token returns a valid JWT token"""
        user_id = "USR-123456"
        role = "SECURITYADMIN"
        
        token = create_token(user_id, role)
        
        self.assertIsInstance(token, str)
        self.assertGreater(len(token), 0)
        
        # Should be decodable as JWT
        decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        self.assertEqual(decoded['user_id'], user_id)
        self.assertEqual(decoded['role'], role)
    
    def test_decode_token_returns_payload(self):
        """Test that decode_token correctly returns the payload"""
        user_id = "USR-123456"
        role = "SECURITYADMIN"
        
        token = create_token(user_id, role)
        decoded = decode_token(token)
        
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded['user_id'], user_id)
        self.assertEqual(decoded['role'], role)
        self.assertIn('exp', decoded)  # Expiration time
        self.assertIn('iat', decoded)  # Issued at time
    
    def test_jwt_round_trip_with_different_roles(self):
        """Test JWT creation and decoding with different user roles"""
        test_cases = [
            ("USR-123", "SECURITYADMIN"),
            ("USR-456", "EMPLOYEE"),
            ("USR-789", "MANAGER")
        ]
        
        for user_id, role in test_cases:
            with self.subTest(user_id=user_id, role=role):
                token = create_token(user_id, role)
                decoded = decode_token(token)
                
                self.assertIsNotNone(decoded)
                self.assertEqual(decoded['user_id'], user_id)
                self.assertEqual(decoded['role'], role)
    
    def test_custom_expiration_time(self):
        """Test that custom expiration time is respected"""
        user_id = "USR-123456"
        role = "SECURITYADMIN"
        expires_hours = 24
        
        token = create_token(user_id, role, expires_hours=expires_hours)
        decoded = decode_token(token)
        
        self.assertIsNotNone(decoded)
        
        # Check expiration time is approximately correct
        exp_timestamp = decoded['exp']
        iat_timestamp = decoded['iat']
        
        expected_duration = expires_hours * 3600  # Convert to seconds
        actual_duration = exp_timestamp - iat_timestamp
        
        # Allow small variance (within 1 minute)
        self.assertAlmostEqual(actual_duration, expected_duration, delta=60)
    
    def test_decode_invalid_token_returns_none(self):
        """Test that decode_token returns None for invalid tokens"""
        invalid_tokens = [
            "",
            "invalid.token.format",
            "not_a_jwt_token",
            "header.payload.invalid_signature",
            None
        ]
        
        for invalid_token in invalid_tokens:
            if invalid_token is not None:
                decoded = decode_token(invalid_token)
                self.assertIsNone(decoded)
    
    def test_decode_expired_token_returns_none(self):
        """Test that decode_token returns None for expired tokens"""
        user_id = "USR-123456"
        role = "SECURITYADMIN"
        
        # Create token with very short expiration
        expires_hours = -1  # Expired 1 hour ago
        
        # Manually create expired token
        payload = {
            "user_id": user_id,
            "role": role,
            "exp": datetime.utcnow() + timedelta(hours=expires_hours),
            "iat": datetime.utcnow() + timedelta(hours=expires_hours - 1)
        }
        
        expired_token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
        decoded = decode_token(expired_token)
        
        self.assertIsNone(decoded)
    
    def test_token_contains_required_claims(self):
        """Test that created tokens contain all required claims"""
        user_id = "USR-123456"
        role = "SECURITYADMIN"
        
        token = create_token(user_id, role)
        decoded = decode_token(token)
        
        required_claims = ['user_id', 'role', 'exp', 'iat']
        
        for claim in required_claims:
            self.assertIn(claim, decoded)
            self.assertIsNotNone(decoded[claim])
    
    def test_token_timestamps_are_logical(self):
        """Test that token timestamps (iat, exp) are logical"""
        user_id = "USR-123456"
        role = "SECURITYADMIN"
        expires_hours = 1
        
        before_creation = datetime.utcnow().replace(microsecond=0)
        token = create_token(user_id, role, expires_hours)
        after_creation = datetime.utcnow().replace(microsecond=0) + timedelta(seconds=1)  # Add buffer
        
        decoded = decode_token(token)
        
        iat = datetime.utcfromtimestamp(decoded['iat'])
        exp = datetime.utcfromtimestamp(decoded['exp'])
        
        # Issued at time should be between before and after creation (with some tolerance)
        self.assertGreaterEqual(iat, before_creation)
        self.assertLessEqual(iat, after_creation)
        
        # Expiration should be after issued at
        self.assertGreater(exp, iat)
        
        # Expiration should be approximately the right duration
        duration = exp - iat
        expected_duration = timedelta(hours=expires_hours)
        
        # Allow small variance (within 1 minute)
        self.assertAlmostEqual(
            duration.total_seconds(),
            expected_duration.total_seconds(),
            delta=60
        )
    
    def test_different_users_get_different_tokens(self):
        """Test that different users get different tokens"""
        role = "SECURITYADMIN"
        
        token1 = create_token("USR-111", role)
        token2 = create_token("USR-222", role)
        
        self.assertNotEqual(token1, token2)
        
        decoded1 = decode_token(token1)
        decoded2 = decode_token(token2)
        
        self.assertEqual(decoded1['user_id'], "USR-111")
        self.assertEqual(decoded2['user_id'], "USR-222")
        self.assertEqual(decoded1['role'], role)
        self.assertEqual(decoded2['role'], role)
    
    def test_token_with_special_characters_in_user_id(self):
        """Test that tokens work with special characters in user_id"""
        special_user_ids = [
            "USR-123-ABC",
            "user@domain.com",
            "user_123",
            "usr.123"
        ]
        
        role = "EMPLOYEE"
        
        for user_id in special_user_ids:
            with self.subTest(user_id=user_id):
                token = create_token(user_id, role)
                decoded = decode_token(token)
                
                self.assertIsNotNone(decoded)
                self.assertEqual(decoded['user_id'], user_id)
                self.assertEqual(decoded['role'], role)