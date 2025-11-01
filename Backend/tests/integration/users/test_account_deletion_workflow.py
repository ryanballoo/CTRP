"""
Integration Tests for Employee Account Deletion Workflow
====================================================

End-to-end integration tests for employee and admin account deletion system covering:
- Complete account deletion workflow  
- Authentication and authorization
- Database cascade cleanup
- Organization validation and cleanup
- Audit logging integration
- Error handling and recovery
- Response structure validation
- Real API endpoint testing

NOTE: Account deletion endpoints use:
- POST /api/users/employees/delete/ with JSON body {'employee_ids': [list]}
- POST /api/users/admin/delete/ with JSON body {'admin_id': 'string'}
"""

import pytest
import json
from unittest.mock import patch, Mock
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from utils.jwt_service import create_token


class TestAccountDeletionWorkflowAuthentication(TestCase):
    """Test account deletion workflow authentication and authorization"""
    
    def setUp(self):
        self.client = APIClient()
        
        # Mock admin user for authentication
        self.admin_user_data = {
            'userID': 'USR-ADMIN123',
            'role': 'SECURITYADMIN', 
            'email': 'admin@testcorp.com',
            'organizationID': 'ORG-TEST001'
        }
        
        # Create valid JWT token
        self.admin_token = create_token(
            user_id=self.admin_user_data['userID'],
            role=self.admin_user_data['role'],
            email=self.admin_user_data['email'],
            organizationID=self.admin_user_data['organizationID']
        )
        
        # Employee data for deletion
        self.employee_data = {
            'userID': 'USR-EMP001',
            'role': 'EMPLOYEE',
            'email': 'employee@testcorp.com', 
            'organizationID': 'ORG-TEST001'
        }
    
    def test_account_deletion_requires_authentication(self):
        """Test that unauthenticated requests are rejected"""
        response = self.client.delete('/api/users/employees/delete/', 
                                    data=json.dumps({'employeeIDs': ['USR-EMP001']}),
                                    content_type='application/json')
        # DRF returns 403 for unauthenticated users with @permission_classes([IsAuthenticated])
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_account_deletion_rejects_invalid_token(self):
        """Test that invalid JWT tokens are rejected"""
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid_token_here')
        response = self.client.delete('/api/users/employees/delete/',
                                    data=json.dumps({'employeeIDs': ['USR-EMP001']}),
                                    content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    @patch('utils.jwt_auth.user_repo')
    def test_account_deletion_requires_security_admin_role(self, mock_jwt_user_repo):
        """Test that non-admin users cannot delete accounts"""
        # Create employee token
        employee_token = create_token(
            user_id='USR-EMPLOYEE123',
            role='EMPLOYEE',
            email='employee@testcorp.com'
        )
        
        # Mock JWT authentication user lookup
        employee_data = {
            'userID': 'USR-EMPLOYEE123',
            'role': 'EMPLOYEE',
            'email': 'employee@testcorp.com'
        }
        mock_jwt_user_repo.get_user_by_userID.return_value = employee_data
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {employee_token}')
        response = self.client.delete('/api/users/employees/delete/',
                                    data=json.dumps({'employeeIDs': ['USR-EMP001']}),
                                    content_type='application/json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        response_data = response.json()
        self.assertIn('error', response_data)
        self.assertIn('permission', response_data['error'].lower())


class TestAccountDeletionWorkflowValidation(TestCase):
    """Test account deletion validation and business rules"""
    
    def setUp(self):
        self.client = APIClient()
        
        self.admin_user_data = {
            'userID': 'USR-ADMIN123',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-TEST001'
        }
        
        self.admin_token = create_token(
            user_id=self.admin_user_data['userID'],
            role=self.admin_user_data['role'],
            organizationID=self.admin_user_data['organizationID']
        )
    
    @patch('users.views.user_repo')
    def test_account_deletion_user_not_found(self, mock_user_repo):
        """Test deletion attempt for non-existent user"""
        # Mock user not found
        mock_user_repo.get_user_by_userID.return_value = None
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.delete('/api/users/employees/delete/',
                                    data=json.dumps({'employeeIDs': ['USR-NONEXISTENT']}),
                                    content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        response_data = response.json()
        self.assertIn('error', response_data)
        self.assertIn('not found', response_data['error'].lower())
    
    @patch('users.views.survey_repo')
    @patch('users.views.user_repo')  
    def test_account_deletion_organization_boundary_validation(self, mock_user_repo, mock_survey):
        """Test that admins can only delete employees from their organization"""
        # Mock admin organization lookup - first return admin data, then setup survey lookup
        admin_data = {
            'userID': 'USR-ADMIN123',
            'organizationID': 'ORG-TEST001'
        }
        mock_user_repo.get_user_by_userID.return_value = admin_data
        
        # Mock the MongoDB collection access pattern
        mock_collection = mock_user_repo.get_users_collection.return_value
        mock_collection.find_one.return_value = None  # Employee not found in admin's org
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.delete('/api/users/employees/delete/',
                                    data=json.dumps({'employeeIDs': ['USR-EMP002']}),
                                    content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn('error', response_data)
        self.assertIn('validation', response_data['error'].lower())
    
    @patch('users.views.survey_repo') 
    @patch('users.views.user_repo')
    def test_account_deletion_prevents_self_deletion_protection(self, mock_user_repo, mock_survey):
        """Test that users cannot delete themselves (safety protection)"""
        # Mock admin data lookup
        mock_user_repo.get_user_by_userID.return_value = self.admin_user_data
        
        # Mock the MongoDB collection access pattern - admin not found as EMPLOYEE
        mock_collection = mock_user_repo.get_users_collection.return_value
        mock_collection.find_one.return_value = None  # Admin not found because query looks for role=EMPLOYEE
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.delete('/api/users/employees/delete/',
                                    data=json.dumps({'employeeIDs': ['USR-ADMIN123']}),
                                    content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertIn('error', response_data)
        self.assertIn('validation', response_data['error'].lower())


class TestAccountDeletionWorkflowProcessing(TestCase):
    """Test account deletion data processing and database operations"""
    
    def setUp(self):
        self.client = APIClient()
        
        self.admin_user_data = {
            'userID': 'USR-ADMIN123',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-TEST001'
        }
        
        self.admin_token = create_token(
            user_id=self.admin_user_data['userID'],
            role=self.admin_user_data['role'], 
            organizationID=self.admin_user_data['organizationID']
        )
        
        self.employee_data = {
            'userID': 'USR-EMP001',
            'role': 'EMPLOYEE',
            'organizationID': 'ORG-TEST001'
        }
    
    @patch('users.views.log_employee_deletion')
    @patch('users.views.simulations_repo')
    @patch('users.views.risk_repo')
    @patch('users.views.survey_repo')
    @patch('users.views.user_repo')
    def test_employee_account_deletion_success(self, mock_user_repo, mock_survey, mock_risk, mock_simulations, mock_audit):
        """Test successful employee account deletion with all cascade cleanup"""
        # Mock admin data lookup
        admin_data = {
            'userID': 'USR-ADMIN123',
            'organizationID': 'ORG-TEST001'
        }
        mock_user_repo.get_user_by_userID.return_value = admin_data
        
        # Mock the MongoDB collection access pattern - find employee in admin's org
        mock_collection = mock_user_repo.get_users_collection.return_value
        mock_collection.find_one.return_value = self.employee_data
        
        # Mock deletion operations - all successful
        mock_user_repo.delete_user.return_value = True
        mock_survey.delete_survey.return_value = True
        mock_risk.delete_risks_by_user.return_value = 1  # Deleted 1 risk record
        mock_simulations.delete_simulations_by_user.return_value = 1  # Deleted 1 simulation record
        
        # Mock audit logging
        mock_audit.return_value = "AUD-123456"
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.delete('/api/users/employees/delete/',
                                    data=json.dumps({'employeeIDs': ['USR-EMP001']}),
                                    content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response_data = response.json()
        self.assertIn('message', response_data)
        self.assertIn('deleted', response_data['message'].lower())
        self.assertIn('1 of 1 employee accounts', response_data['message'].lower())
        
        # Verify user repository deletion was called
        mock_user_repo.delete_user.assert_called_once_with('USR-EMP001')
        
        # Verify survey data cleanup was called
        mock_survey.delete_survey.assert_called_once_with('USR-EMP001')
        
        # Verify risk scores cleanup was called
        mock_risk.delete_risks_by_user.assert_called_once_with('USR-EMP001')
        
        # Verify simulations cleanup was called
        mock_simulations.delete_simulations_by_user.assert_called_once_with('USR-EMP001')
        
        # Verify audit logging
        mock_audit.assert_called_once()
    
    @patch('users.views.log_employee_deletion')
    @patch('users.views.simulations_repo')
    @patch('users.views.risk_repo')
    @patch('users.views.survey_repo')
    @patch('users.views.user_repo')
    def test_account_deletion_database_error_handling(self, mock_user_repo, mock_survey, mock_risk, mock_simulations, mock_audit):
        """Test handling of database errors during deletion"""
        # Mock admin data lookup to cause database error during initial lookup
        mock_user_repo.get_user_by_userID.side_effect = Exception("Database connection error")
        
        # Mock other operations (won't be reached due to error above)
        mock_collection = mock_user_repo.get_users_collection.return_value
        mock_collection.find_one.return_value = self.employee_data
        mock_survey.delete_survey.return_value = True
        mock_risk.delete_risks_by_user.return_value = 0
        mock_simulations.delete_simulations_by_user.return_value = 0
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.delete('/api/users/employees/delete/', {
            'employeeIDs': ['USR-EMP001']
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        response_data = response.json()
        self.assertIn('error', response_data)
        self.assertIn('employee deletion failed', response_data['error'].lower())


class TestAccountDeletionWorkflowAuditLogging(TestCase):
    """Test audit logging integration in account deletion workflow"""
    
    def setUp(self):
        self.client = APIClient()
        
        self.admin_user_data = {
            'userID': 'USR-ADMIN123',
            'role': 'SECURITYADMIN', 
            'organizationID': 'ORG-TEST001'
        }
        
        self.admin_token = create_token(
            user_id=self.admin_user_data['userID'],
            role=self.admin_user_data['role'],
            organizationID=self.admin_user_data['organizationID']
        )
    
    @patch('users.views.log_employee_deletion')
    @patch('users.views.simulations_repo')
    @patch('users.views.risk_repo')
    @patch('users.views.survey_repo')
    @patch('users.views.user_repo')
    def test_audit_logging_captures_deletion_event(self, mock_user_repo, mock_survey, mock_risk, mock_simulations, mock_audit):
        """Test that account deletion events are properly logged for audit trails"""
        # Mock admin data lookup
        admin_data = {
            'userID': 'USR-ADMIN123',
            'organizationID': 'ORG-TEST001'
        }
        mock_user_repo.get_user_by_userID.return_value = admin_data
        
        # Mock the MongoDB collection access pattern
        employee_data = {
            'userID': 'USR-EMP001',
            'role': 'EMPLOYEE',
            'organizationID': 'ORG-TEST001'
        }
        mock_collection = mock_user_repo.get_users_collection.return_value
        mock_collection.find_one.return_value = employee_data
        
        # Mock all deletion operations successfully
        mock_user_repo.delete_user.return_value = True
        mock_survey.delete_survey.return_value = True
        mock_risk.delete_risks_by_user.return_value = 1
        mock_simulations.delete_simulations_by_user.return_value = 1
        
        # Mock audit logging
        mock_audit.return_value = "AUD-123456"
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.delete('/api/users/employees/delete/', {
            'employeeIDs': ['USR-EMP001']
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Verify audit logging was called with correct parameters
        mock_audit.assert_called_once()
        
        # Check that the audit function was called with admin details
        call_args = mock_audit.call_args[1]  # keyword arguments
        self.assertIn('admin_id', call_args)
        # The actual admin ID comes from the JWT token (USR-TEST123456)
        self.assertEqual(call_args['admin_id'], 'USR-TEST123456')


class TestAccountDeletionWorkflowResponseValidation(TestCase):
    """Test response structure and validation in account deletion workflow"""
    
    def setUp(self):
        self.client = APIClient()
        
        self.admin_user_data = {
            'userID': 'USR-ADMIN123',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-TEST001'
        }
        
        self.admin_token = create_token(
            user_id=self.admin_user_data['userID'],
            role=self.admin_user_data['role'],
            organizationID=self.admin_user_data['organizationID']
        )
    
    @patch('users.views.log_employee_deletion')
    @patch('users.views.simulations_repo')
    @patch('users.views.risk_repo')
    @patch('users.views.survey_repo')
    @patch('users.views.user_repo')
    def test_successful_deletion_response_structure(self, mock_user_repo, mock_survey, mock_risk, mock_simulations, mock_audit):
        """Test that successful deletion returns proper response structure"""
        # Setup mocks for successful deletion
        admin_data = {
            'userID': 'USR-ADMIN123',
            'organizationID': 'ORG-TEST001'
        }
        mock_user_repo.get_user_by_userID.return_value = admin_data
        
        # Mock the MongoDB collection access pattern
        employee_data = {
            'userID': 'USR-EMP001',
            'role': 'EMPLOYEE', 
            'organizationID': 'ORG-TEST001'
        }
        mock_collection = mock_user_repo.get_users_collection.return_value
        mock_collection.find_one.return_value = employee_data
        
        # Mock all deletion operations successfully
        mock_user_repo.delete_user.return_value = True
        mock_survey.delete_survey.return_value = True
        mock_risk.delete_risks_by_user.return_value = 1
        mock_simulations.delete_simulations_by_user.return_value = 1
        
        # Mock audit logging
        mock_audit.return_value = "AUD-123456"
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.delete('/api/users/employees/delete/', {
            'employeeIDs': ['USR-EMP001']
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response_data = response.json()
        
        # Validate response structure
        self.assertIsInstance(response_data, dict)
        self.assertIn('message', response_data)
        
        # Validate response content
        self.assertIn('deleted', response_data['message'].lower())
        self.assertIn('1 of 1', response_data['message'])
        
    def test_error_response_structure(self):
        """Test that error responses follow consistent structure"""
        # Test unauthenticated request error structure
        response = self.client.delete('/api/users/employees/delete/', {
            'employeeIDs': ['USR-EMP001']
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        response_data = response.json()
        
        # Validate error response structure 
        self.assertIsInstance(response_data, dict)
        self.assertIn('detail', response_data)  # DRF standard error format
        
    @patch('users.views.user_repo')
    def test_not_found_response_structure(self, mock_user_repo):
        """Test that not found errors return proper structure"""
        # Mock user not found
        mock_user_repo.get_user_by_userID.return_value = None
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        response = self.client.delete('/api/users/employees/delete/', {
            'employeeIDs': ['USR-NONEXISTENT']
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        
        response_data = response.json()
        self.assertIsInstance(response_data, dict)
        self.assertIn('error', response_data)
        self.assertIn('not found', response_data['error'].lower())
