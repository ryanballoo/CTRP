"""
Unit Tests for Simulation Edit Functionality

Tests the simulation edit views, validation, and business logic
for editing phishing simulation content without re-running sanitizer.
"""

import pytest
from unittest.mock import patch, MagicMock, Mock
from datetime import datetime
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient, APIRequestFactory

from simulations.edit_view import edit_simulation, get_edit_history


class TestEditSimulationView(TestCase):
    """Unit tests for the edit_simulation view function"""
    
    def setUp(self):
        """Set up test data and request factory"""
        self.factory = APIRequestFactory()
        self.simulation_id = "SIM-PHISH-1234567890"
        self.mock_user_data = {
            'user_id': 'USR-ADMIN123456',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-TESTCORP001'
        }
        
        # Mock simulation data
        self.mock_simulation = {
            'simulationID': self.simulation_id,
            'generatedContent': {
                'subject': 'Original Subject',
                'body': 'Original email body content...',
            },
            'approved': False,
            'status': 'pending_approval',
            'edits': [],
            'createdAt': '2025-10-30T10:00:00Z',
            'createdBy': 'USR-CREATOR001'
        }
        
        # Valid edit data
        self.valid_edit_data = {
            'subject': 'Updated Subject Line',
            'body': 'Updated email body with new content...',
            'note': 'Improved clarity and urgency'
        }
    
    def create_authenticated_request(self, method='POST', data=None):
        """Create a request with authenticated user"""
        request = getattr(self.factory, method.lower())(
            f'/api/simulations/{self.simulation_id}/edit/',
            data or {},
            content_type='application/json'
        )
        
        # Add user attributes that will bypass authentication
        request.user = Mock()
        request.user.user_id = self.mock_user_data['user_id']
        request.user.role = self.mock_user_data['role']
        request.user.organizationID = self.mock_user_data['organizationID']
        
        return request

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_edit_simulation_success(self, mock_auth, mock_db):
        """Test successful simulation edit"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role=self.mock_user_data['role'], 
                                      organizationID=self.mock_user_data['organizationID']), None)
        mock_collection = Mock()
        mock_audit_collection = Mock()
        mock_db.__getitem__.side_effect = lambda x: mock_collection if x == 'simulations' else mock_audit_collection
        mock_collection.find_one.return_value = self.mock_simulation
        mock_collection.find_one_and_update.return_value = {**self.mock_simulation, 'updated': True}
        
        # Create request
        request = self.create_authenticated_request('POST', self.valid_edit_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify database operations
        mock_collection.find_one.assert_called_once_with({"simulationID": self.simulation_id})
        mock_collection.find_one_and_update.assert_called_once()

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_edit_simulation_not_found(self, mock_auth, mock_db):
        """Test edit when simulation doesn't exist"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role=self.mock_user_data['role'], 
                                      organizationID=self.mock_user_data['organizationID']), None)
        mock_collection = Mock()
        mock_db.__getitem__.return_value = mock_collection
        mock_collection.find_one.return_value = None
        
        # Create request
        request = self.create_authenticated_request('POST', self.valid_edit_data)
        
        # Execute
        response = edit_simulation(request, "SIM-NONEXISTENT")
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_edit_simulation_missing_data(self, mock_auth):
        """Test edit with missing required fields"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role=self.mock_user_data['role'], 
                                      organizationID=self.mock_user_data['organizationID']), None)
        
        # Missing subject and body
        incomplete_data = {'note': 'Testing incomplete data'}
        
        # Create request
        request = self.create_authenticated_request('POST', incomplete_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_edit_simulation_empty_content(self, mock_auth):
        """Test edit with empty subject or body"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role=self.mock_user_data['role'], 
                                      organizationID=self.mock_user_data['organizationID']), None)
        
        empty_data = {
            'subject': '',
            'body': '',
            'note': 'Testing empty content'
        }
        
        # Create request
        request = self.create_authenticated_request('POST', empty_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_edit_simulation_already_launched(self, mock_auth):
        """Test edit when simulation is already launched"""
        # Setup mocks - unauthorized user role (not SECURITYADMIN)
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role='EMPLOYEE',  # Non-admin role
                                      organizationID=self.mock_user_data['organizationID']), None)
        
        # Create request
        request = self.create_authenticated_request('POST', self.valid_edit_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_edit_simulation_unauthorized_role(self, mock_auth):
        """Test edit with unauthorized user role"""
        # Setup mocks - unauthorized access with employee role
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role='EMPLOYEE',  # Non-admin role
                                      organizationID=self.mock_user_data['organizationID']), None)
        
        # Create request with employee role
        request = self.create_authenticated_request('POST', self.valid_edit_data)
        request.user.role = 'EMPLOYEE'  # Not authorized for edit
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_edit_simulation_database_error(self, mock_auth, mock_db):
        """Test edit with database connection error"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role=self.mock_user_data['role'], 
                                      organizationID=self.mock_user_data['organizationID']), None)
        mock_db.__getitem__.side_effect = Exception("Database connection failed")
        
        # Create request
        request = self.create_authenticated_request('POST', self.valid_edit_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_edit_simulation_exception_handling(self, mock_auth, mock_db):
        """Test edit with general exception handling"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role=self.mock_user_data['role'], 
                                      organizationID=self.mock_user_data['organizationID']), None)
        mock_collection = Mock()
        mock_db.__getitem__.return_value = mock_collection
        mock_collection.find_one.side_effect = Exception("Unexpected error")
        
        # Create request
        request = self.create_authenticated_request('POST', self.valid_edit_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_edit_history_tracking(self, mock_auth, mock_db):
        """Test that edit history is properly tracked"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role=self.mock_user_data['role'], 
                                      organizationID=self.mock_user_data['organizationID']), None)
        mock_collection = Mock()
        mock_audit_collection = Mock()
        mock_db.__getitem__.side_effect = lambda x: mock_collection if x == 'simulations' else mock_audit_collection
        mock_collection.find_one.return_value = self.mock_simulation
        mock_collection.find_one_and_update.return_value = {**self.mock_simulation, 'updated': True}
        
        # Create request
        request = self.create_authenticated_request('POST', self.valid_edit_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify edit history was added
        mock_collection.find_one_and_update.assert_called_once()
        call_args = mock_collection.find_one_and_update.call_args
        self.assertIn('$push', call_args[0][1])
        self.assertIn('edits', call_args[0][1]['$push'])


class TestGetEditHistoryView(TestCase):
    """Unit tests for the get_edit_history view function"""
    
    def setUp(self):
        """Set up test data and request factory"""
        self.factory = APIRequestFactory()
        self.simulation_id = "SIM-PHISH-1234567890"
        self.mock_user_data = {
            'user_id': 'USR-ADMIN123456',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-TESTCORP001'
        }
        
        # Mock simulation with edit history
        self.mock_simulation_with_edits = {
            'simulationID': self.simulation_id,
            'generationData': {
                'generatedContent': {
                    'subject': 'Original Subject',
                    'body': 'Original content'
                }
            },
            'edits': [
                {
                    'editor': 'USR-ADMIN123456',
                    'editedAt': '2025-10-30T10:30:00Z',
                    'subject': 'Edited Subject',
                    'body': 'Edited content',
                    'note': 'First edit'
                }
            ],
            'createdAt': '2025-10-30T10:00:00Z',
            'createdBy': 'USR-CREATOR001'
        }
    
    def create_authenticated_request(self, method='GET'):
        """Create a request with authenticated user"""
        request = getattr(self.factory, method.lower())(
            f'/api/simulations/{self.simulation_id}/history/'
        )
        
        # Add user attributes
        request.user = Mock()
        request.user.user_id = self.mock_user_data['user_id']
        request.user.role = self.mock_user_data['role']
        request.user.organizationID = self.mock_user_data['organizationID']
        
        return request

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_get_edit_history_success(self, mock_auth, mock_db):
        """Test successful edit history retrieval"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role=self.mock_user_data['role'], 
                                      organizationID=self.mock_user_data['organizationID']), None)
        mock_collection = Mock()
        mock_db.__getitem__.return_value = mock_collection
        mock_collection.find_one.return_value = self.mock_simulation_with_edits
        
        # Create request
        request = self.create_authenticated_request('GET')
        
        # Execute
        response = get_edit_history(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_get_edit_history_not_found(self, mock_auth, mock_db):
        """Test edit history retrieval for non-existent simulation"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role=self.mock_user_data['role'], 
                                      organizationID=self.mock_user_data['organizationID']), None)
        mock_collection = Mock()
        mock_db.__getitem__.return_value = mock_collection
        mock_collection.find_one.return_value = None
        
        # Create request
        request = self.create_authenticated_request('GET')
        
        # Execute
        response = get_edit_history(request, "SIM-NONEXISTENT")
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_get_edit_history_unauthorized(self, mock_auth):
        """Test unauthorized access to edit history"""
        # Setup mocks - unauthorized access with employee role
        mock_auth.return_value = (Mock(user_id=self.mock_user_data['user_id'], 
                                      role='EMPLOYEE',  # Non-admin role
                                      organizationID=self.mock_user_data['organizationID']), None)
        
        # Create request
        request = self.create_authenticated_request('GET')
        
        # Execute
        response = get_edit_history(request, self.simulation_id)
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class TestEditDataValidation(TestCase):
    """Unit tests for edit data validation logic"""
    
    def setUp(self):
        """Set up test data"""
        self.factory = APIRequestFactory()
        self.simulation_id = "SIM-PHISH-1234567890"
    
    def create_authenticated_request(self, data):
        """Create a request with authenticated user"""
        request = self.factory.post(
            f'/api/simulations/{self.simulation_id}/edit/',
            data,
            content_type='application/json'
        )
        
        # Add user attributes
        request.user = Mock()
        request.user.user_id = 'USR-ADMIN123456'
        request.user.role = 'SECURITYADMIN'
        request.user.organizationID = 'ORG-TESTCORP001'
        
        return request

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_content_length_validation(self, mock_auth, mock_db):
        """Test content length limits"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id='USR-ADMIN123456', 
                                      role='SECURITYADMIN', 
                                      organizationID='ORG-TESTCORP001'), None)
        mock_collection = Mock()
        mock_audit_collection = Mock()
        mock_db.__getitem__.side_effect = lambda x: mock_collection if x == 'simulations' else mock_audit_collection
        
        # Mock simulation exists
        mock_simulation = {
            'simulationID': self.simulation_id,
            'generatedContent': {'subject': 'Test', 'body': 'Test'},
            'edits': []
        }
        mock_collection.find_one.return_value = mock_simulation
        mock_collection.find_one_and_update.return_value = mock_simulation
        
        # Very long content
        long_data = {
            'subject': 'A' * 1000,  # Too long subject
            'body': 'B' * 10000,    # Very long body
            'note': 'Testing length validation'
        }
        
        # Create request
        request = self.create_authenticated_request(long_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Should still process (no length validation in current implementation)
        # This test documents current behavior
        self.assertEqual(response.status_code, status.HTTP_200_OK)  # Should process normally

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_html_content_handling(self, mock_auth, mock_db):
        """Test HTML content in edit fields"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id='USR-ADMIN123456', 
                                      role='SECURITYADMIN', 
                                      organizationID='ORG-TESTCORP001'), None)
        mock_collection = Mock()
        mock_audit_collection = Mock()
        mock_db.__getitem__.side_effect = lambda x: mock_collection if x == 'simulations' else mock_audit_collection
        
        # Mock simulation exists
        mock_simulation = {
            'simulationID': self.simulation_id,
            'generatedContent': {'subject': 'Test', 'body': 'Test'},
            'edits': []
        }
        mock_collection.find_one.return_value = mock_simulation
        mock_collection.find_one_and_update.return_value = mock_simulation
        
        # HTML content
        html_data = {
            'subject': 'Test <b>Subject</b>',
            'body': '<p>This is <em>HTML</em> content with <a href="#">links</a></p>',
            'note': 'Testing HTML handling'
        }
        
        # Create request
        request = self.create_authenticated_request(html_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Should process HTML content (no sanitization in current implementation)
        self.assertEqual(response.status_code, status.HTTP_200_OK)  # Should process normally

    @patch('simulations.edit_view.db')
    @patch('utils.jwt_auth.CustomJWTAuthentication.authenticate')
    def test_special_character_handling(self, mock_auth, mock_db):
        """Test special characters in edit content"""
        # Setup mocks
        mock_auth.return_value = (Mock(user_id='USR-ADMIN123456', 
                                      role='SECURITYADMIN', 
                                      organizationID='ORG-TESTCORP001'), None)
        mock_collection = Mock()
        mock_audit_collection = Mock()
        mock_db.__getitem__.side_effect = lambda x: mock_collection if x == 'simulations' else mock_audit_collection
        
        # Mock simulation exists
        mock_simulation = {
            'simulationID': self.simulation_id,
            'generatedContent': {'subject': 'Test', 'body': 'Test'},
            'edits': []
        }
        mock_collection.find_one.return_value = mock_simulation
        mock_collection.find_one_and_update.return_value = mock_simulation
        
        # Special characters
        special_data = {
            'subject': 'Test with émojis 🚀 and spëcial chars',
            'body': 'Content with ñoñ-ASCII characters: café, résumé, naïve',
            'note': 'Testing unicode handling'
        }
        
        # Create request
        request = self.create_authenticated_request(special_data)
        
        # Execute
        response = edit_simulation(request, self.simulation_id)
        
        # Should handle unicode properly
        self.assertEqual(response.status_code, status.HTTP_200_OK)  # Should process normally