"""
Simple diagnostic test to verify Django test setup
"""

from unittest.mock import patch
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

# Mock MongoDB before any imports that might trigger connections
import sys
from tests.mock_mongodb import mock_db

# Patch MongoDB at module level
sys.modules['database.mongoConnection.mongoConnection'] = type(sys)('mock_mongo')
sys.modules['database.mongoConnection.mongoConnection'].db = mock_db


class TestDjangoSetup(TestCase):
    """Basic tests to verify Django configuration"""
    
    def setUp(self):
        """Set up test client"""
        self.client = APIClient()
    
    def test_health_check_endpoint(self):
        """Test that we can reach a basic endpoint"""
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200)
        
    def test_admin_signup_endpoint_exists(self):
        """Test that admin signup endpoint exists (should return 400 for empty POST)"""
        response = self.client.post('/api/users/admin-signup/', {})
        # Should return 400 for bad request, not 404 (not found)
        self.assertNotEqual(response.status_code, 404)
        
    def test_login_endpoint_exists(self):
        """Test that login endpoint exists"""
        response = self.client.post('/api/users/login/', {})
        self.assertNotEqual(response.status_code, 404)
        
    def test_me_endpoint_exists(self):
        """Test that me endpoint exists"""
        response = self.client.get('/api/users/me/')
        self.assertNotEqual(response.status_code, 404)