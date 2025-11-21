"""
Integration Tests for Simulation Delete Workflow

Tests the complete simulation deletion workflow including:
- Authentication and authorization
- Database operations
- Organization boundary validation
- Error handling and edge cases
"""

import pytest
import uuid
from unittest.mock import patch, MagicMock, Mock
from datetime import datetime
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from utils.jwt_service import create_token


class TestSimulationDeleteIntegration(TestCase):
    """Integration tests for simulation deletion workflow"""
    
    def setUp(self):
        """Set up test data"""
        self.client = APIClient()
        self.simulation_id = f"SIM-PHISH-{uuid.uuid4().hex[:12].upper()}"
        
        # Admin user mock data
        self.admin_user = {
            'userID': 'USR-ADMIN123456',
            'email': 'admin@testcorp.com',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-TESTCORP001',
            'firstName': 'Admin',
            'lastName': 'User'
        }
        
        # Employee user mock data
        self.employee_user = {
            'userID': 'USR-EMPLOYEE001',
            'email': 'employee@testcorp.com',
            'role': 'EMPLOYEE',
            'organizationID': 'ORG-TESTCORP001',
            'firstName': 'Employee',
            'lastName': 'User'
        }
        
        # Mock simulation data
        self.mock_simulation = {
            'simulationID': self.simulation_id,
            'generatedContent': {
                'subject': 'Test Phishing Email',
                'body': 'This is a test phishing email body',
                'fromAddress': 'noreply@testphish.com'
            },
            'approved': False,
            'status': 'pending_approval',
            'organizationID': 'ORG-TESTCORP001',
            'createdAt': datetime.utcnow().isoformat(),
            'createdBy': self.admin_user['userID'],
            'metadata': {
                'difficulty': 'medium',
                'attack_vector': 'credential_harvesting'
            }
        }
        
        # Create JWT token for admin
        self.admin_token = create_token(
            user_id=self.admin_user['userID'],
            role=self.admin_user['role'],
            email=self.admin_user['email']
        )
        
        # Create JWT token for employee
        self.employee_token = create_token(
            user_id=self.employee_user['userID'],
            role=self.employee_user['role'],
            email=self.employee_user['email']
        )

    @patch('simulations.views.deleteSimulation')
    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_simulation_success(self, mock_user_repo, mock_get_sim, mock_delete):
        """Test successful simulation deletion by authorized admin"""
        mock_user_repo.return_value = self.admin_user
        mock_get_sim.return_value = self.mock_simulation
        mock_delete.return_value = True
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data['success'] is True
        assert 'deleted successfully' in data['message']
        mock_delete.assert_called_once_with(self.simulation_id)

    @patch('simulations.views.getSimulationByID')
    def test_delete_simulation_no_authentication(self, mock_get_sim):
        """Test that deletion requires authentication"""
        mock_get_sim.return_value = self.mock_simulation
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        # Accept either 401 or 403 - both indicate authentication/authorization failure
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]

    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_simulation_unauthorized_role(self, mock_user_repo, mock_get_sim):
        """Test that employees cannot delete simulations"""
        mock_user_repo.return_value = self.employee_user
        mock_get_sim.return_value = self.mock_simulation
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.employee_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        data = response.json()
        assert data['success'] is False
        assert 'SECURITYADMIN role required' in data['error']

    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_simulation_not_found(self, mock_user_repo, mock_get_sim):
        """Test deletion of non-existent simulation"""
        mock_user_repo.return_value = self.admin_user
        mock_get_sim.return_value = None
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        assert data['success'] is False
        assert 'not found' in data['message']

    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_simulation_cross_organization_blocked(self, mock_user_repo, mock_get_sim):
        """Test that admins cannot delete simulations from other organizations"""
        mock_user_repo.return_value = self.admin_user
        different_org_simulation = {
            **self.mock_simulation,
            'organizationID': 'ORG-DIFFERENT001'
        }
        mock_get_sim.return_value = different_org_simulation
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        data = response.json()
        assert data['success'] is False
        assert 'can only delete simulations from your organization' in data['error']

    @patch('simulations.views.deleteSimulation')
    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_simulation_database_error(self, mock_user_repo, mock_get_sim, mock_delete):
        """Test handling of database errors during deletion"""
        mock_user_repo.return_value = self.admin_user
        mock_get_sim.return_value = self.mock_simulation
        mock_delete.side_effect = Exception("Database connection error")
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        data = response.json()
        assert data['success'] is False
        assert 'Failed to delete simulation' in data['message']

    @patch('simulations.views.deleteSimulation')
    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_simulation_deletion_failure(self, mock_user_repo, mock_get_sim, mock_delete):
        """Test handling when deletion returns False (soft failure)"""
        mock_user_repo.return_value = self.admin_user
        mock_get_sim.return_value = self.mock_simulation
        mock_delete.return_value = False
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        data = response.json()
        assert data['success'] is False
        assert 'Failed to delete simulation' in data['message']

    def test_delete_simulation_invalid_token(self):
        """Test deletion with invalid JWT token"""
        response = self.client.delete(
            f'/api/simulations/{self.simulation_id}/delete/',
            HTTP_AUTHORIZATION='Bearer invalid_token_xyz'
        )
        
        # Accept either 401 or 403 - both indicate authentication/authorization failure
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]




class TestDeleteWorkflowIntegration(TestCase):
    """Test complete delete workflow scenarios"""
    
    def setUp(self):
        self.client = APIClient()
        self.simulation_id = f"SIM-PHISH-{uuid.uuid4().hex[:12].upper()}"
        
        self.admin_user = {
            'userID': 'USR-ADMIN999',
            'email': 'workflow@testcorp.com',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-WORKFLOW001',
            'firstName': 'Workflow',
            'lastName': 'Admin'
        }
        
        self.admin_token = create_token(
            user_id=self.admin_user['userID'],
            role=self.admin_user['role'],
            email=self.admin_user['email']
        )

    @patch('simulations.views.deleteSimulation')
    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_approved_simulation(self, mock_user_repo, mock_get_sim, mock_delete):
        """Test deletion of approved simulation (should still be allowed)"""
        mock_user_repo.return_value = self.admin_user
        approved_simulation = {
            'simulationID': self.simulation_id,
            'approved': True,
            'status': 'approved',
            'organizationID': 'ORG-WORKFLOW001',
            'generatedContent': {'subject': 'Test', 'body': 'Test body'}
        }
        mock_get_sim.return_value = approved_simulation
        mock_delete.return_value = True
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data['success'] is True

    @patch('simulations.views.deleteSimulation')
    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_launched_simulation(self, mock_user_repo, mock_get_sim, mock_delete):
        """Test deletion of launched simulation (should still be allowed)"""
        mock_user_repo.return_value = self.admin_user
        launched_simulation = {
            'simulationID': self.simulation_id,
            'approved': True,
            'status': 'launched',
            'launched': True,
            'launchedAt': datetime.utcnow().isoformat(),
            'organizationID': 'ORG-WORKFLOW001',
            'generatedContent': {'subject': 'Test', 'body': 'Test body'}
        }
        mock_get_sim.return_value = launched_simulation
        mock_delete.return_value = True
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        # Should succeed - there's no status check preventing deletion
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data['success'] is True


class TestDeleteErrorHandling(TestCase):
    """Test error handling for deletion operations"""
    
    def setUp(self):
        self.client = APIClient()
        self.simulation_id = f"SIM-PHISH-{uuid.uuid4().hex[:12].upper()}"
        
        self.admin_user = {
            'userID': 'USR-ERRORTEST001',
            'email': 'errortest@testcorp.com',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-ERRORTEST001',
            'firstName': 'Error',
            'lastName': 'Test'
        }
        
        self.admin_token = create_token(
            user_id=self.admin_user['userID'],
            role=self.admin_user['role'],
            email=self.admin_user['email']
        )

    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_exception_handling(self, mock_user_repo, mock_get_sim):
        """Test that exceptions are caught and handled gracefully"""
        mock_user_repo.return_value = self.admin_user
        mock_get_sim.side_effect = Exception("Unexpected database error")
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        data = response.json()
        assert data['success'] is False
        assert 'Failed to delete simulation' in data['message']

    @patch('simulations.views.deleteSimulation')
    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_delete_with_special_characters_in_id(self, mock_user_repo, mock_get_sim, mock_delete):
        """Test deletion with special simulation ID format"""
        mock_user_repo.return_value = self.admin_user
        special_id = "SIM-PHISH-SPECIAL-123"
        mock_get_sim.return_value = {
            'simulationID': special_id,
            'organizationID': 'ORG-ERRORTEST001',
            'generatedContent': {'subject': 'Test', 'body': 'Test body'}
        }
        mock_delete.return_value = True
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{special_id}/delete/')
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data['success'] is True


class TestDeleteResponseValidation(TestCase):
    """Test response format and content validation"""
    
    def setUp(self):
        self.client = APIClient()
        self.simulation_id = f"SIM-PHISH-{uuid.uuid4().hex[:12].upper()}"
        
        self.admin_user = {
            'userID': 'USR-VALIDATE001',
            'email': 'validate@testcorp.com',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-VALIDATE001',
            'firstName': 'Validate',
            'lastName': 'User'
        }
        
        self.admin_token = create_token(
            user_id=self.admin_user['userID'],
            role=self.admin_user['role'],
            email=self.admin_user['email']
        )

    @patch('simulations.views.deleteSimulation')
    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_successful_deletion_response_structure(self, mock_user_repo, mock_get_sim, mock_delete):
        """Test that successful deletion returns proper response structure"""
        mock_user_repo.return_value = self.admin_user
        mock_get_sim.return_value = {
            'simulationID': 'Test Simulation Name',
            'organizationID': 'ORG-VALIDATE001',
            'generatedContent': {'subject': 'Test', 'body': 'Test body'}
        }
        mock_delete.return_value = True
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        # Validate response structure
        assert 'success' in data
        assert 'message' in data
        assert isinstance(data['success'], bool)
        assert isinstance(data['message'], str)
        assert data['success'] is True
        assert 'Test Simulation Name' in data['message']

    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_error_response_structure(self, mock_user_repo, mock_get_sim):
        """Test that error responses have proper structure"""
        mock_user_repo.return_value = self.admin_user
        mock_get_sim.return_value = None
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        
        # Validate error response structure
        assert 'success' in data
        assert 'message' in data
        assert isinstance(data['success'], bool)
        assert isinstance(data['message'], str)
        assert data['success'] is False

    @patch('simulations.views.getSimulationByID')
    @patch('utils.jwt_auth.user_repo.get_user_by_userID')
    def test_forbidden_response_structure(self, mock_user_repo, mock_get_sim):
        """Test that forbidden responses have proper structure with error field"""
        mock_user_repo.return_value = self.admin_user
        mock_get_sim.return_value = {
            'simulationID': self.simulation_id,
            'organizationID': 'ORG-DIFFERENT001',
            'generatedContent': {'subject': 'Test', 'body': 'Test body'}
        }
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        response = self.client.delete(f'/api/simulations/{self.simulation_id}/delete/')
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
        data = response.json()
        
        # Validate forbidden response structure
        assert 'success' in data
        assert 'error' in data
        assert isinstance(data['success'], bool)
        assert isinstance(data['error'], str)
        assert data['success'] is False
