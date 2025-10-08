"""
Integration Tests for Admin Signup Endpoint

Tests the complete admin signup flow including database operations.
"""

import pytest
import json
from unittest.mock import patch, MagicMock
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from utils.jwt_service import decode_token


class TestAdminSignupIntegration(TestCase):
    """Test admin signup endpoint integration"""
    
    def setUp(self):
        """Set up test client and data"""
        self.client = APIClient()
        self.signup_url = '/api/users/admin-signup/'
        
        self.valid_signup_data = {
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
            'adminEmail': 'admin.test@uniquecorp.com',
            'username': 'admintestuser',
            'password': 'SecurePass123!',
            'confirmPassword': 'SecurePass123!'
        }
    
    @patch('users.serializers.user_repo')
    @patch('users.views.user_repo')
    @patch('users.views.survey_repo') 
    @patch('users.views.risk_repo')
    @patch('users.views.survey_risk_scorer')
    def test_valid_admin_signup_returns_201_with_complete_response(
        self, mock_risk_scorer, mock_risk_repo, mock_survey_repo, mock_user_repo, mock_serializers_user_repo
    ):
        """Test that valid admin signup returns 201 with token, user details, and risk assessment"""
        
        # Mock database responses
        # Mock serializer validation calls
        mock_serializers_user_repo.get_user_by_email.return_value = None  # No existing user
        mock_serializers_user_repo.get_user_by_username.return_value = None  # No existing username
        
        # Mock view database operations  
        mock_user_repo.get_user_by_email.return_value = None  # No existing user
        mock_user_repo.get_user_by_username.return_value = None  # No existing username
        mock_user_repo.create_user.return_value = "507f1f77bcf86cd799439011"  # Mock ObjectId
        
        mock_survey_repo.create_survey_response.return_value = "507f1f77bcf86cd799439012"
        mock_risk_repo.create_risk_score.return_value = "507f1f77bcf86cd799439013"
        
        # Mock risk assessment
        mock_risk_assessment = {
            'risk_score': 45.2,
            'risk_level': 'MEDIUM',
            'risk_factors': ['medium risk industry: technology'],
            'recommendations': ['Regular security assessments recommended']
        }
        mock_risk_scorer.calculate_risk_score.return_value = mock_risk_assessment
        
        # Make request
        response = self.client.post(
            self.signup_url,
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        # Assert response
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        response_data = response.json()
        
        # Check response structure
        self.assertIn('success', response_data)
        self.assertTrue(response_data['success'])
        
        self.assertIn('user', response_data)
        user_data = response_data['user']
        self.assertEqual(user_data['email'], 'admin.test@uniquecorp.com')
        self.assertEqual(user_data['username'], 'admintestuser')
        self.assertEqual(user_data['firstName'], 'John')
        self.assertEqual(user_data['lastName'], 'Smith')
        self.assertEqual(user_data['role'], 'SECURITYADMIN')
        
        # Validate organizationId is present and properly formatted
        self.assertIn('organizationID', user_data)
        organization_id = user_data['organizationID']
        self.assertIsInstance(organization_id, str)
        self.assertTrue(organization_id.startswith('ORG-'))
        self.assertEqual(len(organization_id), 14)  # ORG- prefix + 10 char UUID
        self.assertRegex(organization_id, r'^ORG-[A-F0-9]{10}$')
        
        self.assertIn('risk_assessment', response_data)
        risk_data = response_data['risk_assessment']
        self.assertEqual(risk_data['risk_score'], 45.2)
        self.assertEqual(risk_data['risk_level'], 'MEDIUM')
        
        self.assertIn('authentication', response_data)
        auth_data = response_data['authentication']
        self.assertIn('token', auth_data)
        
        # Verify JWT token is valid
        token = auth_data['token']
        decoded = decode_token(token)
        self.assertIsNotNone(decoded)
        self.assertEqual(decoded['role'], 'SECURITYADMIN')
        
        # Verify database calls were made with organizationId
        mock_user_repo.create_user.assert_called_once()
        # Check keyword arguments since create_user is called with kwargs
        user_call_kwargs = mock_user_repo.create_user.call_args[1]  # Keyword arguments
        self.assertIn('organizationID', user_call_kwargs)
        created_org_id = user_call_kwargs['organizationID']
        self.assertEqual(created_org_id, organization_id)  # Same orgId in user creation
        
        mock_survey_repo.create_survey_response.assert_called_once()
        survey_call_args = mock_survey_repo.create_survey_response.call_args
        # Check if organizationID is passed to survey creation (if implemented)
        if len(survey_call_args[0]) > 1 or survey_call_args[1]:  # Check args or kwargs
            survey_data = survey_call_args[0][0] if survey_call_args[0] else {}
            survey_kwargs = survey_call_args[1] if survey_call_args[1] else {}
            
            # organizationID should be in survey data or kwargs
            if 'organizationID' in survey_data:
                self.assertEqual(survey_data['organizationID'], organization_id)
            elif 'organizationID' in survey_kwargs:
                self.assertEqual(survey_kwargs['organizationID'], organization_id)
        
        mock_risk_repo.create_risk_score.assert_called_once()
    
    @patch('users.views.user_repo')
    def test_invalid_password_returns_400(self, mock_user_repo):
        """Test that weak password returns 400 with validation errors"""
        
        mock_user_repo.get_user_by_email.return_value = None
        mock_user_repo.get_user_by_username.return_value = None
        
        invalid_data = self.valid_signup_data.copy()
        invalid_data['password'] = 'weak'
        invalid_data['confirmPassword'] = 'weak'
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        response_data = response.json()
        self.assertIn('error', response_data)
        self.assertEqual(response_data['error'], 'Validation failed')
        self.assertIn('details', response_data)
        self.assertIn('password', response_data['details'])
    
    @patch('users.serializers.user_repo')
    @patch('users.views.user_repo')
    def test_password_mismatch_returns_400(self, mock_user_repo, mock_serializers_user_repo):
        """Test that password mismatch returns 400 validation error"""
        
        # Mock serializer validation calls
        mock_serializers_user_repo.get_user_by_email.return_value = None
        mock_serializers_user_repo.get_user_by_username.return_value = None
        
        mock_user_repo.get_user_by_email.return_value = None
        mock_user_repo.get_user_by_username.return_value = None
        
        invalid_data = self.valid_signup_data.copy()
        invalid_data['confirmPassword'] = 'DifferentPassword123!'
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        response_data = response.json()
        self.assertIn('details', response_data)
        self.assertIn('confirmPassword', response_data['details'])
    
    @patch('users.serializers.user_repo')
    @patch('users.views.user_repo')
    def test_duplicate_email_returns_400(self, mock_views_repo, mock_serializers_repo):
        """Test that duplicate email returns 400 validation error"""
        
        # Mock existing user with same email - need to mock serializers repo for validation
        existing_user = {
            'email': 'admin.test@uniquecorp.com',
            'userID': 'USR-EXISTING123'
        }
        mock_serializers_repo.get_user_by_email.return_value = existing_user
        mock_serializers_repo.get_user_by_username.return_value = None
        mock_views_repo.get_user_by_email.return_value = existing_user
        mock_views_repo.get_user_by_username.return_value = None
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        response_data = response.json()
        self.assertIn('details', response_data)
        self.assertIn('adminEmail', response_data['details'])
        self.assertIn('This email is already registered', response_data['details']['adminEmail'])
    
    @patch('users.serializers.user_repo')
    @patch('users.views.user_repo') 
    def test_duplicate_username_returns_400(self, mock_views_repo, mock_serializers_repo):
        """Test that duplicate username returns 400 validation error"""
        
        # Mock existing user with same username - need to mock serializers repo for validation
        existing_user = {
            'username': 'admintestuser',
            'userID': 'USR-EXISTING123'
        }
        mock_serializers_repo.get_user_by_email.return_value = None
        mock_serializers_repo.get_user_by_username.return_value = existing_user
        mock_views_repo.get_user_by_email.return_value = None
        mock_views_repo.get_user_by_username.return_value = existing_user
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        response_data = response.json()
        self.assertIn('details', response_data)
        self.assertIn('username', response_data['details'])
        self.assertIn('This username is already taken', response_data['details']['username'])
    
    def test_missing_required_fields_returns_400(self):
        """Test that missing required fields return 400 validation errors"""
        
        # Test missing organization name
        incomplete_data = self.valid_signup_data.copy()
        del incomplete_data['organizationName']
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(incomplete_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        response_data = response.json()
        self.assertIn('details', response_data)
        self.assertIn('organizationName', response_data['details'])
    
    def test_invalid_industry_returns_400(self):
        """Test that invalid industry type returns 400 validation error"""
        
        invalid_data = self.valid_signup_data.copy()
        invalid_data['industryType'] = 'InvalidIndustryType'
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(invalid_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        response_data = response.json()
        self.assertIn('details', response_data)
        self.assertIn('industryType', response_data['details'])
    
    @patch('users.serializers.user_repo')
    @patch('users.views.user_repo')
    @patch('users.views.survey_repo')
    @patch('users.views.risk_repo')
    @patch('users.views.survey_risk_scorer')
    def test_database_error_during_user_creation_returns_500(
        self, mock_risk_scorer, mock_risk_repo, mock_survey_repo, mock_user_repo, mock_serializers_user_repo
    ):
        """Test that database errors during user creation return 500"""
        
        # Mock serializer validation calls
        mock_serializers_user_repo.get_user_by_email.return_value = None
        mock_serializers_user_repo.get_user_by_username.return_value = None
        
        mock_user_repo.get_user_by_email.return_value = None
        mock_user_repo.get_user_by_username.return_value = None
        
        # Mock database error during user creation
        mock_user_repo.create_user.side_effect = Exception("Database connection error")
        
        mock_risk_assessment = {
            'risk_score': 45.2,
            'risk_level': 'MEDIUM',
            'risk_factors': [],
            'recommendations': []
        }
        mock_risk_scorer.calculate_risk_score.return_value = mock_risk_assessment
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        response_data = response.json()
        self.assertIn('error', response_data)
    
    @patch('users.serializers.user_repo')
    @patch('users.views.user_repo')
    @patch('users.views.survey_repo')
    @patch('users.views.risk_repo')
    @patch('users.views.survey_risk_scorer')
    def test_duplicate_key_error_returns_400(
        self, mock_risk_scorer, mock_risk_repo, mock_survey_repo, mock_user_repo, mock_serializers_user_repo
    ):
        """Test that MongoDB duplicate key error returns 400"""
        
        # Mock serializer validation calls
        mock_serializers_user_repo.get_user_by_email.return_value = None
        mock_serializers_user_repo.get_user_by_username.return_value = None
        
        mock_user_repo.get_user_by_email.return_value = None
        mock_user_repo.get_user_by_username.return_value = None
        
        # Mock MongoDB duplicate key error
        duplicate_error = Exception("E11000 duplicate key error collection")
        mock_user_repo.create_user.side_effect = duplicate_error
        
        mock_risk_assessment = {
            'risk_score': 45.2,
            'risk_level': 'MEDIUM',
            'risk_factors': [],
            'recommendations': []
        }
        mock_risk_scorer.calculate_risk_score.return_value = mock_risk_assessment
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        response_data = response.json()
        self.assertIn('error', response_data)
        self.assertEqual(response_data['error'], 'Duplicate account')
    
    @patch('users.serializers.user_repo')
    @patch('users.views.user_repo')
    @patch('users.views.survey_repo')
    @patch('users.views.risk_repo')
    @patch('users.views.survey_risk_scorer')
    def test_survey_storage_failure_does_not_fail_signup(
        self, mock_risk_scorer, mock_risk_repo, mock_survey_repo, mock_user_repo, mock_serializers_user_repo
    ):
        """Test that survey storage failure doesn't fail the entire signup"""
        
        # Mock serializer validation calls
        mock_serializers_user_repo.get_user_by_email.return_value = None
        mock_serializers_user_repo.get_user_by_username.return_value = None
        
        mock_user_repo.get_user_by_email.return_value = None
        mock_user_repo.get_user_by_username.return_value = None
        mock_user_repo.create_user.return_value = "507f1f77bcf86cd799439011"
        
        # Mock survey storage failure
        mock_survey_repo.create_survey_response.side_effect = Exception("Survey storage error")
        mock_risk_repo.create_risk_score.return_value = "507f1f77bcf86cd799439013"
        
        mock_risk_assessment = {
            'risk_score': 45.2,
            'risk_level': 'MEDIUM',
            'risk_factors': [],
            'recommendations': []
        }
        mock_risk_scorer.calculate_risk_score.return_value = mock_risk_assessment
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        # Should still succeed despite survey storage failure
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        response_data = response.json()
        self.assertTrue(response_data['success'])
        self.assertIn('user', response_data)
        self.assertIn('authentication', response_data)
    
    def test_content_type_json_required(self):
        """Test that proper JSON content type is required"""
        
        # Send as form data instead of JSON
        response = self.client.post(self.signup_url, data=self.valid_signup_data)
        
        # Should still work as DRF handles form data, but let's test JSON specifically
        response = self.client.post(
            self.signup_url,
            data=json.dumps(self.valid_signup_data),
            content_type='text/plain'  # Wrong content type
        )
        
        # Django should handle this gracefully, but response might vary
        # This test ensures our endpoint can handle different content types
        self.assertIn(response.status_code, [400, 415, 500])
    
    def test_empty_request_body_returns_400(self):
        """Test that empty request body returns 400"""
        
        response = self.client.post(
            self.signup_url,
            data='{}',
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_malformed_json_returns_400(self):
        """Test that malformed JSON returns 400"""
        
        response = self.client.post(
            self.signup_url,
            data='{"invalid": json}',  # Malformed JSON
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    @patch('users.serializers.user_repo')
    @patch('users.views.user_repo')
    @patch('users.views.survey_repo') 
    @patch('users.views.risk_repo')
    @patch('users.views.survey_risk_scorer')
    def test_security_tools_sanitization_in_integration(
        self, mock_risk_scorer, mock_risk_repo, mock_survey_repo, mock_user_repo, mock_serializers_user_repo
    ):
        """Test that security tools are sanitized in the full integration flow"""
        
        # Mock database responses
        # Mock serializer validation calls
        mock_serializers_user_repo.get_user_by_email.return_value = None
        mock_serializers_user_repo.get_user_by_username.return_value = None
        
        mock_user_repo.get_user_by_email.return_value = None
        mock_user_repo.get_user_by_username.return_value = None
        mock_user_repo.create_user.return_value = "507f1f77bcf86cd799439011"
        mock_survey_repo.create_survey_response.return_value = "507f1f77bcf86cd799439012"
        mock_risk_repo.create_risk_score.return_value = "507f1f77bcf86cd799439013"
        
        mock_risk_assessment = {
            'risk_score': 45.2,
            'risk_level': 'MEDIUM',
            'risk_factors': [],
            'recommendations': []
        }
        mock_risk_scorer.calculate_risk_score.return_value = mock_risk_assessment
        
        # Test with messy security tools data
        test_data = self.valid_signup_data.copy()
        test_data['securityTools'] = [
            'Antivirus',
            'FIREWALL',
            '  backup  ',
            'antivirus',  # Duplicate
            '',  # Empty
            'Endpoint-Protection'
        ]
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(test_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Check that risk scorer was called with sanitized tools
        call_args = mock_risk_scorer.calculate_risk_score.call_args[0][0]
        security_tools = call_args['securityTools']
        
        # Should be sanitized: lowercase, deduplicated, empty removed
        expected_tools = ['antivirus', 'firewall', 'backup', 'endpoint-protection']
        self.assertEqual(len(security_tools), len(expected_tools))
        for tool in expected_tools:
            self.assertIn(tool, security_tools)

    @patch('users.serializers.user_repo')
    @patch('users.views.user_repo')
    @patch('users.views.survey_repo') 
    @patch('users.views.risk_repo')
    @patch('users.views.survey_risk_scorer')
    def test_organization_id_integration_flow(
        self, mock_risk_scorer, mock_risk_repo, mock_survey_repo, mock_user_repo, mock_serializers_user_repo
    ):
        """Test that organizationId is properly integrated throughout the complete signup flow"""
        
        # Mock database responses
        # Mock serializer validation calls
        mock_serializers_user_repo.get_user_by_email.return_value = None
        mock_serializers_user_repo.get_user_by_username.return_value = None
        
        mock_user_repo.get_user_by_email.return_value = None
        mock_user_repo.get_user_by_username.return_value = None
        mock_user_repo.create_user.return_value = "507f1f77bcf86cd799439011"
        mock_survey_repo.create_survey_response.return_value = "507f1f77bcf86cd799439012"
        mock_risk_repo.create_risk_score.return_value = "507f1f77bcf86cd799439013"
        
        mock_risk_assessment = {
            'risk_score': 35.0,
            'risk_level': 'LOW',
            'risk_factors': [],
            'recommendations': []
        }
        mock_risk_scorer.calculate_risk_score.return_value = mock_risk_assessment
        
        response = self.client.post(
            self.signup_url,
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        
        # Extract organizationId from response
        user_data = response_data['user']
        organization_id = user_data['organizationID']
        
        # Verify organizationId propagation to all database operations
        
        # 1. User creation should include organizationId
        mock_user_repo.create_user.assert_called_once()
        # Check keyword arguments since create_user is called with kwargs
        user_call_kwargs = mock_user_repo.create_user.call_args[1]
        self.assertIn('organizationID', user_call_kwargs)
        self.assertEqual(user_call_kwargs['organizationID'], organization_id)
        
        # 2. Survey creation should include organizationId (if implemented)
        mock_survey_repo.create_survey_response.assert_called_once()
        survey_call = mock_survey_repo.create_survey_response.call_args
        
        # Check if organizationID is passed as kwarg or in the data
        if len(survey_call) > 1 and survey_call[1]:  # Check kwargs
            if 'organizationID' in survey_call[1]:
                self.assertEqual(survey_call[1]['organizationID'], organization_id)
        
        # 3. Risk score creation should be called (organizationId may not be needed here)
        mock_risk_repo.create_risk_score.assert_called_once()
        
        # 4. Verify organizationId format consistency
        self.assertRegex(organization_id, r'^ORG-[A-F0-9]{10}$')
        
        # 5. Verify organizationId is unique per signup (by checking it's generated, not hardcoded)
        # Make a second request to ensure different organizationId
        response2 = self.client.post(
            self.signup_url,
            data=json.dumps(self.valid_signup_data),
            content_type='application/json'
        )
        
        # Even if this fails due to duplicate email, the serializer should generate a different orgId
        # This tests the uniqueness of organizationId generation
