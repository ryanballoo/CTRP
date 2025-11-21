"""
Integration Tests for Phishing API Endpoints
============================================

Tests for the complete phishing generation workflow including API endpoints,
service layer, and database operations. Uses mock MongoDB for testing.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import json
from datetime import datetime, timezone

import sys
import os
import django
from django.test import TestCase, Client
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

# Mock Django settings for testing
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()


class PhishingAPIIntegrationTests(APITestCase):
    """Integration tests for phishing generation API endpoints"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.client = APIClient()
        
        # Mock user with proper attributes
        self.mock_user = Mock()
        self.mock_user.user_id = "test_admin_123"
        self.mock_user.role = "SECURITYADMIN"
        self.mock_user.organizationID = "ORG-TEST-001"
        
        # Mock JWT token
        self.test_token = "test.jwt.token"
        
    def _authenticate(self):
        """Helper method to authenticate requests"""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.test_token}')
        
    @patch('ml.api.phishing_api.phishing_service')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_generate_phishing_email_success(self, mock_auth, mock_service):
        """Test successful phishing email generation"""
        # Mock authentication
        mock_auth.return_value = (self.mock_user, None)
        
        # Mock service response
        mock_service.generate_phishing_email.return_value = {
            "success": True,
            "simulation_id": "SIM-PHISH-1697123456",
            "generated_content": {
                "subject": "Urgent: Invoice Verification Required",
                "body": "Dear team, please review the attached invoice...",
                "metadata": {"model": "llama3:8b"}
            },
            "sanitization_report": {"changes_made": [], "risk_level": "LOW"},
            "generation_metadata": {
                "prompt_type": "template",
                "difficulty": "INTERMEDIATE"
            }
        }
        
        self._authenticate()
        
        # Test request
        data = {
            "prompt_type": "template",
            "department": "Finance",
            "attack_vector": "invoice_scam",
            "difficulty": "INTERMEDIATE"
        }
        
        response = self.client.post('/api/ml/phishing/generate/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['simulation_id'], "SIM-PHISH-1697123456")
        self.assertIn('generated_content', response.data)
        
        # Verify service was called correctly
        mock_service.generate_phishing_email.assert_called_once_with(
            admin_user_id="test_admin_123",
            organization_id="ORG-TEST-001",
            generation_request=data
        )
    
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_generate_phishing_email_unauthorized_role(self, mock_auth):
        """Test generation with unauthorized role"""
        # Mock user with insufficient permissions
        unauthorized_user = Mock()
        unauthorized_user.role = "USER"
        mock_auth.return_value = (unauthorized_user, None)
        
        self._authenticate()
        
        data = {
            "prompt_type": "template",
            "department": "Finance", 
            "attack_vector": "invoice_scam",
            "difficulty": "INTERMEDIATE"
        }
        
        response = self.client.post('/api/ml/phishing/generate/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(response.data['success'])
        self.assertIn("SECURITYADMIN role required", response.data['error'])
    
    @patch('ml.api.phishing_api.phishing_service')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_generate_phishing_email_validation_error(self, mock_auth, mock_service):
        """Test generation with validation error"""
        mock_auth.return_value = (self.mock_user, None)
        
        # Mock service validation error
        mock_service.generate_phishing_email.return_value = {
            "success": False,
            "error": "Missing required field: difficulty",
            "error_type": "VALIDATION_ERROR"
        }
        
        self._authenticate()
        
        # Invalid data (missing difficulty)
        data = {
            "prompt_type": "template",
            "department": "Finance",
            "attack_vector": "invoice_scam"
        }
        
        response = self.client.post('/api/ml/phishing/generate/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn("Missing required field", response.data['error'])
    
    @patch('ml.api.phishing_api.phishing_service')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_approve_phishing_email_success(self, mock_auth, mock_service):
        """Test successful phishing email approval"""
        mock_auth.return_value = (self.mock_user, None)
        
        # Mock service response
        mock_service.approve_phishing_email.return_value = {
            "success": True,
            "message": "Phishing email approved successfully",
            "approved_at": "2025-10-20T12:00:00Z"
        }
        
        self._authenticate()
        
        simulation_id = "SIM-PHISH-1697123456"
        response = self.client.post(f'/api/ml/phishing/{simulation_id}/approve/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn("approved successfully", response.data['message'])
        
        # Verify service was called correctly
        mock_service.approve_phishing_email.assert_called_once_with(
            simulation_id=simulation_id,
            admin_user_id="test_admin_123",
            organization_id="ORG-TEST-001"
        )
    
    @patch('ml.api.phishing_api.phishing_service')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_approve_phishing_email_not_found(self, mock_auth, mock_service):
        """Test approval of non-existent simulation"""
        mock_auth.return_value = (self.mock_user, None)
        
        mock_service.approve_phishing_email.return_value = {
            "success": False,
            "error": "Simulation not found",
            "error_type": "NOT_FOUND"
        }
        
        self._authenticate()
        
        response = self.client.post('/api/ml/phishing/INVALID-ID/approve/')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(response.data['success'])
    
    @patch('ml.api.phishing_api.phishing_service')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_list_phishing_emails_success(self, mock_auth, mock_service):
        """Test successful listing of phishing emails"""
        mock_auth.return_value = (self.mock_user, None)
        
        # Mock service response
        mock_service.get_phishing_emails.return_value = {
            "success": True,
            "phishing_emails": [
                {
                    "simulation_id": "SIM-PHISH-001",
                    "subject": "Invoice Verification",
                    "preview": "Dear team, please verify...",
                    "template_type": "Finance",
                    "difficulty": "INTERMEDIATE",
                    "approved": True,
                    "created_at": "2025-10-20T12:00:00Z"
                },
                {
                    "simulation_id": "SIM-PHISH-002",
                    "subject": "Security Alert",
                    "preview": "Your account requires...",
                    "template_type": "IT",
                    "difficulty": "ADVANCED",
                    "approved": False,
                    "created_at": "2025-10-20T11:00:00Z"
                }
            ],
            "total_count": 2
        }
        
        self._authenticate()
        
        response = self.client.get('/api/ml/phishing/list/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertEqual(len(response.data['phishing_emails']), 2)
        self.assertEqual(response.data['total_count'], 2)
        
        # Verify service was called correctly
        mock_service.get_phishing_emails.assert_called_once_with(
            organization_id="ORG-TEST-001",
            filters=None
        )
    
    @patch('ml.api.phishing_api.phishing_service')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_list_phishing_emails_with_filters(self, mock_auth, mock_service):
        """Test listing with filters"""
        mock_auth.return_value = (self.mock_user, None)
        
        mock_service.get_phishing_emails.return_value = {
            "success": True,
            "phishing_emails": [],
            "total_count": 0
        }
        
        self._authenticate()
        
        # Test with query parameters
        response = self.client.get('/api/ml/phishing/list/?approved=true&difficulty=ADVANCED')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify filters were passed correctly
        call_args = mock_service.get_phishing_emails.call_args
        filters = call_args[1]['filters']
        self.assertTrue(filters['approved'])
        self.assertEqual(filters['difficulty'], 'ADVANCED')
    
    @patch('ml.api.phishing_api.phishing_service')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate') 
    def test_get_phishing_email_details_success(self, mock_auth, mock_service):
        """Test getting phishing email details"""
        mock_auth.return_value = (self.mock_user, None)
        
        mock_service.get_phishing_email_details.return_value = {
            "success": True,
            "simulation": {
                "simulationID": "SIM-PHISH-001",
                "type": "phishing",
                "organizationID": "ORG-TEST-001",
                "generationData": {
                    "generatedContent": {
                        "subject": "Test Subject",
                        "body": "Test Body"
                    }
                }
            }
        }
        
        self._authenticate()
        
        response = self.client.get('/api/ml/phishing/SIM-PHISH-001/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('simulation', response.data)
    
    @patch('ml.api.phishing_api.phishing_service')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_get_phishing_templates_success(self, mock_auth, mock_service):
        """Test getting available templates"""
        mock_auth.return_value = (self.mock_user, None)
        
        mock_service.get_available_templates.return_value = {
            "success": True,
            "templates": {
                "departments": ["Finance", "HR", "IT"],
                "attack_vectors": ["invoice_scam", "credential_harvest"],
                "difficulty_levels": ["BEGINNER", "INTERMEDIATE", "ADVANCED"]
            }
        }
        
        self._authenticate()
        
        response = self.client.get('/api/ml/phishing/templates/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('templates', response.data)
    
    @patch('ml.api.phishing_api.phishing_service')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_test_llama_connection_success(self, mock_auth, mock_service):
        """Test LLaMA connection test"""
        mock_auth.return_value = (self.mock_user, None)
        
        mock_service.llama_handler.test_connection.return_value = {
            "success": True,
            "message": "Connected to Ollama server",
            "model_available": True
        }
        
        self._authenticate()
        
        response = self.client.get('/api/ml/phishing/test-connection/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('service_info', response.data)
    
    def test_unauthenticated_access(self):
        """Test that unauthenticated requests are rejected"""
        # No authentication headers
        response = self.client.post('/api/ml/phishing/generate/', {})
        # Django returns 403 for forbidden access (instead of 401 for unauthenticated)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class PhishingWorkflowIntegrationTests(TestCase):
    """Integration tests for complete phishing generation workflow"""
    
    @patch('ml.services.phishing_service.createSimulation')
    @patch('ml.services.phishing_service.updateSimulation')
    @patch('ml.services.phishing_service.user_repo.get_user_by_userID')
    def test_complete_generation_workflow(self, mock_get_user, mock_update_sim, mock_create_sim):
        """Test complete workflow from generation to database storage"""
        # Mock user data
        mock_get_user.return_value = {
            "userID": "test_admin_123",
            "role": "SECURITYADMIN",
            "organizationID": "ORG-TEST-001"
        }
        
        # Mock database operations
        mock_create_sim.return_value = "inserted_id"
        mock_update_sim.return_value = True
        
        # Mock LLaMA service and sanitizer at service level
        with patch('ml.services.phishing_service.LLaMA3Handler') as mock_handler_class, \
             patch('ml.services.phishing_service.PhishingContentSanitizer') as mock_sanitizer_class:
            
            mock_handler = Mock()
            mock_handler.test_connection.return_value = {"success": True}
            mock_handler.generate_phishing_email.return_value = {
                "success": True,
                "subject": "Test Subject",
                "body": "Test Body",
                "metadata": {"model": "llama3:8b"}
            }
            mock_handler_class.return_value = mock_handler
            
            mock_sanitizer = Mock()
            mock_sanitizer.sanitize_email.return_value = {
                "subject": "Test Subject",
                "body": "Test Body [This is a cybersecurity training simulation]",
                "is_safe": True,
                "sanitization_report": {"risk_level": "LOW", "changes_made": []}
            }
            mock_sanitizer_class.return_value = mock_sanitizer
            
            # Import and test service
            from ml.services.phishing_service import PhishingGenerationService
            service = PhishingGenerationService()
            
            request = {
                "prompt_type": "template",
                "department": "Finance",
                "attack_vector": "invoice_scam", 
                "difficulty": "INTERMEDIATE",
                "industry": "technology",
                "urgency_level": "high"
            }
            
            result = service.generate_phishing_email(
                admin_user_id="test_admin_123",
                organization_id="ORG-TEST-001",
                generation_request=request
            )
            
            # Verify workflow success
            self.assertTrue(result.get("success", False))
            self.assertIn("simulation_id", result)
            self.assertIn("generated_content", result)
            
            # Verify database operations were called
            mock_create_sim.assert_called_once()
            mock_update_sim.assert_called_once()


if __name__ == '__main__':
    unittest.main()
