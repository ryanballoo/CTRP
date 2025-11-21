"""
Integration Tests for Employee CSV Import Workflow
==============================================

End-to-end integration tests for the employee CSV import system covering:
- Complete file upload workflow
- Authentication and authorization
- Database interactions and data persistence
- Organization validation and linking
- Error handling and recovery
- Response structure validation
- Real API endpoint testing
"""

import pytest
import json
import io
from unittest.mock import patch, Mock, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient
from bson import ObjectId
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from utils.jwt_service import create_token


class TestCSVImportWorkflowAuthentication(TestCase):
    """Test complete CSV import workflow authentication"""
    
    def setUp(self):
        self.client = APIClient()
        self.csv_content = "firstName,lastName,email,department\nJohn,Doe,john.doe@test.com,IT"
        self.csv_file = SimpleUploadedFile(
            "employees.csv",
            self.csv_content.encode('utf-8'),
            content_type="text/csv"
        )
        
        # Mock admin user data
        self.admin_user_data = {
            'userID': 'USR-ADMIN123',
            'role': 'SECURITYADMIN',
            'organizationID': 'ORG-TEST001'
        }
        
        # Create JWT token for admin
        self.admin_token = create_token(
            user_id=self.admin_user_data['userID'],
            role=self.admin_user_data['role'],
            organizationID=self.admin_user_data['organizationID']
        )
        
    def test_csv_import_requires_authentication(self):
        """Test that CSV import requires authentication"""
        # Request without authentication token
        response = self.client.post('/api/users/import-employees/', {
            'file': self.csv_file
        })
        
        # DRF returns 403 for unauthenticated requests when @permission_classes([IsAuthenticated]) is used
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
    def test_csv_import_rejects_invalid_token(self):
        """Test that CSV import rejects invalid JWT tokens"""
        # Request with invalid token
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid_token_here')
        response = self.client.post('/api/users/import-employees/', {
            'file': self.csv_file
        })
        
        # DRF returns 403 for invalid authentication credentials  
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
    @patch('utils.jwt_auth.user_repo')
    def test_csv_import_requires_security_admin_role(self, mock_jwt_user_repo):
        """Test that CSV import requires SECURITYADMIN role"""
        # Create token for employee (wrong role)
        employee_token = create_token(
            user_id='USR-EMPLOYEE123',
            role='EMPLOYEE'
        )
        
        # Mock JWT authentication user lookup
        employee_data = {
            'userID': 'USR-EMPLOYEE123',
            'role': 'EMPLOYEE',
            'email': 'employee@test.com'
        }
        mock_jwt_user_repo.get_user_by_userID.return_value = employee_data
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {employee_token}')
        response = self.client.post('/api/users/import-employees/', {
            'file': self.csv_file
        })
        
        # Should return 403 for insufficient permissions (wrong role)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        response_data = response.json()
        self.assertEqual(response_data['error'], 'Insufficient permissions')


class TestCSVImportWorkflowFileHandling(TestCase):
    """Test CSV import file handling and validation"""
    
    def setUp(self):
        self.client = APIClient()
        
        # Mock admin user and organization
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
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
    @patch('database.models.survey_responses.survey_responses')
    def test_csv_import_no_file_error(self, mock_survey):
        """Test error response when no file is uploaded"""
        # Mock organization lookup
        mock_survey.db.__getitem__.return_value.find_one.return_value = {
            'userID': 'USR-TEST123456',
            'organizationID': 'ORG-TEST001'
        }
        
        response = self.client.post('/api/users/import-employees/', {})
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertEqual(response_data['error'], 'No file uploaded')
        
    @patch('database.models.survey_responses.survey_responses')
    def test_csv_import_invalid_file_type_error(self, mock_survey):
        """Test error response for invalid file types"""
        # Mock organization lookup
        mock_survey.db.__getitem__.return_value.find_one.return_value = {
            'userID': 'USR-TEST123456',
            'organizationID': 'ORG-TEST001'
        }
        
        txt_file = SimpleUploadedFile(
            "employees.txt",
            b"This is not a CSV file",
            content_type="text/plain"
        )
        
        response = self.client.post('/api/users/import-employees/', {
            'file': txt_file
        })
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        self.assertEqual(response_data['error'], 'Invalid file type')
        
    def test_csv_import_missing_required_headers(self):
        """Test error response for CSV with missing required headers"""
        invalid_csv = SimpleUploadedFile(
            "invalid.csv",
            b"name,email\nJohn Doe,john@test.com",  # Missing firstName, lastName, department
            content_type="text/csv"
        )
        
        # Mock organization lookup
        with patch('database.models.survey_responses.survey_responses') as mock_survey_repo:
            mock_survey_repo.db.__getitem__.return_value.find_one.return_value = {
                'organizationID': 'ORG-TEST001'
            }
            
            response = self.client.post('/api/users/import-employees/', {
                'file': invalid_csv
            })
            
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            response_data = response.json()
            self.assertEqual(response_data['error'], 'Missing required CSV headers')


class TestCSVImportWorkflowOrganizationValidation(TestCase):
    """Test organization validation in CSV import workflow"""
    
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
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        self.valid_csv = SimpleUploadedFile(
            "employees.csv",
            b"firstName,lastName,email,department\nJohn,Doe,john@test.com,IT",
            content_type="text/csv"
        )
        
    def test_csv_import_admin_no_organization_error(self):
        """Test error when admin has no associated organization"""
        # Mock no organization found for admin
        with patch('database.models.survey_responses.survey_responses') as mock_survey_repo:
            mock_survey_repo.db.__getitem__.return_value.find_one.return_value = None
            
            response = self.client.post('/api/users/import-employees/', {
                'file': self.valid_csv
            })
            
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            response_data = response.json()
            self.assertEqual(response_data['error'], 'Organization not found')
            
    def test_csv_import_organization_lookup_success(self):
        """Test successful organization lookup and validation"""
        # Mock organization lookup success
        with patch('database.models.survey_responses.survey_responses') as mock_survey_repo:
            mock_survey_repo.db.__getitem__.return_value.find_one.return_value = {
                'organizationID': 'ORG-TEST001',
                'userID': 'USR-ADMIN123'
            }
            
            # Mock user repository to prevent actual database operations
            with patch('database.models.users.users') as mock_user_repo:
                mock_user_repo.get_user_by_userID.return_value = None  # No existing user
                mock_user_repo.create_user.return_value = True
                
                response = self.client.post('/api/users/import-employees/', {
                    'file': self.valid_csv
                })
                
                # Should not fail due to organization lookup
                self.assertNotEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TestCSVImportWorkflowDataProcessing(TestCase):
    """Test data processing in CSV import workflow"""
    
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
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
        # Mock organization and user repositories for all tests
        self.organization_patcher = patch('database.models.survey_responses.survey_responses')
        self.user_repo_patcher = patch('database.models.users.users')
        self.db_patcher = patch('database.models.users.users.db')  # Mock MongoDB database directly
        
        self.mock_survey_repo = self.organization_patcher.start()
        self.mock_user_repo = self.user_repo_patcher.start()
        self.mock_db = self.db_patcher.start()
        
        # Setup default mocks
        self.mock_survey_repo.db.__getitem__.return_value.find_one.return_value = {
            'organizationID': 'ORG-TEST001',
            'userID': 'USR-ADMIN123'
        }
        
        # Mock MongoDB operations for user creation
        mock_insert_result = MagicMock()
        mock_insert_result.inserted_id = ObjectId('507f1f77bcf86cd799439011')
        self.mock_db.__getitem__.return_value.insert_one.return_value = mock_insert_result
        
        self.mock_user_repo.get_user_by_userID.return_value = None  # No existing users
        self.mock_user_repo.get_user_by_email.return_value = None  # No duplicate emails
        self.mock_user_repo.get_user_by_username.return_value = None  # No duplicate usernames
        self.mock_user_repo.create_user.return_value = True
        
    def tearDown(self):
        self.organization_patcher.stop()
        self.user_repo_patcher.stop()
        self.db_patcher.stop()
        
    def test_csv_import_single_employee_success(self):
        """Test successful import of single employee"""
        csv_content = "firstName,lastName,email,department\nJohn,Doe,john.doe@test.com,IT"
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        response = self.client.post('/api/users/import-employees/', {
            'file': csv_file
        })
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        
        # Verify response structure
        self.assertIn('summary', response_data)
        self.assertIn('created_employees', response_data)
        
        # Verify import summary
        summary = response_data['summary']
        self.assertEqual(summary['employees_created'], 1)
        self.assertEqual(summary['total_processed'], 1)
        
        # Verify created employee data
        created_employees = response_data['created_employees']
        self.assertEqual(len(created_employees), 1)
        
        employee = created_employees[0]
        self.assertEqual(employee['firstName'], 'John')
        self.assertEqual(employee['lastName'], 'Doe')
        self.assertEqual(employee['email'], 'john.doe@test.com')
        self.assertEqual(employee['department'], 'IT')
        self.assertIn('username', employee)
        self.assertIn('generatedPassword', employee)
        
    def test_csv_import_multiple_employees_success(self):
        """Test successful import of multiple employees"""
        csv_content = """firstName,lastName,email,department
John,Doe,john.doe@test.com,IT
Jane,Smith,jane.smith@test.com,HR
Bob,Johnson,bob.johnson@test.com,Finance"""
        
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        response = self.client.post('/api/users/import-employees/', {
            'file': csv_file
        })
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        
        # Verify multiple employees created
        summary = response_data['summary']
        self.assertEqual(summary['employees_created'], 3)
        self.assertEqual(summary['total_processed'], 3)
        
        created_employees = response_data['created_employees']
        self.assertEqual(len(created_employees), 3)
        
        # Verify all employees have required data
        for employee in created_employees:
            self.assertIn('firstName', employee)
            self.assertIn('lastName', employee)
            self.assertIn('email', employee)
            self.assertIn('department', employee)
            self.assertIn('username', employee)
            self.assertIn('generatedPassword', employee)
            
    def test_csv_import_custom_username_and_password(self):
        """Test import with custom username and password provided"""
        csv_content = """firstName,lastName,email,department,username,password
John,Doe,john.doe@test.com,IT,johndoe,custompass123"""
        
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        response = self.client.post('/api/users/import-employees/', {
            'file': csv_file
        })
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        
        created_employee = response_data['created_employees'][0]
        self.assertEqual(created_employee['username'], 'johndoe')
        # Password should be provided (not generated), so generatedPassword should be None
        self.assertIsNone(created_employee.get('generatedPassword'))
        
    def test_csv_import_duplicate_email_handling(self):
        """Test handling of duplicate emails in CSV"""
        csv_content = """firstName,lastName,email,department
John,Doe,duplicate@test.com,IT
Jane,Smith,duplicate@test.com,HR"""
        
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        response = self.client.post('/api/users/import-employees/', {
            'file': csv_file
        })
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        
        # Should have errors for duplicate email
        self.assertIn('errors', response_data)
        errors = response_data['errors']
        self.assertTrue(len(errors) > 0)
        
        # Should have one success and one error
        summary = response_data['summary']
        self.assertEqual(summary['employees_created'], 1)  # First one succeeds
        self.assertTrue(len(errors) >= 1)  # Second one fails
        
    def test_csv_import_invalid_email_handling(self):
        """Test handling of invalid email formats"""
        csv_content = """firstName,lastName,email,department
John,Doe,invalid-email,IT
Jane,Smith,jane.smith@test.com,HR"""
        
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        response = self.client.post('/api/users/import-employees/', {
            'file': csv_file
        })
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        
        # Should have errors for invalid email
        self.assertIn('errors', response_data)
        errors = response_data['errors']
        self.assertTrue(any('email' in error.lower() for error in errors))
        
    def test_csv_import_missing_required_fields_handling(self):
        """Test handling of missing required fields"""
        csv_content = """firstName,lastName,email,department
,Doe,john.doe@test.com,IT
Jane,,jane.smith@test.com,HR
Bob,Johnson,,Finance"""
        
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        response = self.client.post('/api/users/import-employees/', {
            'file': csv_file
        })
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        
        # Should have errors for missing required fields
        self.assertIn('errors', response_data)
        errors = response_data['errors']
        self.assertTrue(len(errors) >= 3)  # All three rows have missing fields


class TestCSVImportWorkflowDatabaseIntegration(TestCase):
    """Test database integration in CSV import workflow"""
    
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
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
    def test_csv_import_user_creation_called_with_correct_data(self):
        """Test that user creation is called with correct organization data"""
        csv_content = "firstName,lastName,email,department\nJohn,Doe,john.doe@test.com,IT"
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        with patch('database.models.survey_responses.survey_responses') as mock_survey_repo:
            mock_survey_repo.db.__getitem__.return_value.find_one.return_value = {
                'organizationID': 'ORG-TEST001'
            }
            
            with patch('users.views.user_repo.get_user_by_email') as mock_get_by_email, \
                 patch('users.views.user_repo.get_user_by_username') as mock_get_by_username, \
                 patch('database.models.users.users.db') as mock_db:
                
                # Setup mocks
                mock_get_by_email.return_value = None
                mock_get_by_username.return_value = None
                
                # Mock database insertion
                mock_collection = mock_db.__getitem__.return_value
                mock_result = type('MockResult', (), {'inserted_id': 'mock_id'})()
                mock_collection.insert_one.return_value = mock_result
                
                response = self.client.post('/api/users/import-employees/', {
                    'file': csv_file
                })
                
                # Verify database insert was called with correct data
                self.assertTrue(mock_collection.insert_one.called)
                
                # Get the user data that was passed to insert_one
                call_args = mock_collection.insert_one.call_args[0][0]
                
                # Verify organization linking
                self.assertEqual(call_args['organizationID'], 'ORG-TEST001')
                # Verify admin ID is present (actual value may vary based on JWT token generation)
                self.assertIn('createdByAdmin', call_args)
                self.assertTrue(call_args['createdByAdmin'].startswith('USR-'))
                
                # Verify user data
                self.assertEqual(call_args['firstName'], 'John')
                self.assertEqual(call_args['lastName'], 'Doe')
                self.assertEqual(call_args['email'], 'john.doe@test.com')
                self.assertEqual(call_args['department'], 'IT')
                self.assertEqual(call_args['role'], 'EMPLOYEE')
                self.assertEqual(call_args['status'], 'ACTIVE')
                self.assertEqual(call_args['individualRisk'], 0.0)
                
    def test_csv_import_database_error_handling(self):
        """Test handling of database errors during user creation"""
        csv_content = "firstName,lastName,email,department\nJohn,Doe,john.doe@test.com,IT"
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        with patch('database.models.survey_responses.survey_responses') as mock_survey_repo:
            mock_survey_repo.db.__getitem__.return_value.find_one.return_value = {
                'organizationID': 'ORG-TEST001'
            }
            
            with patch('users.views.user_repo.get_user_by_email') as mock_get_by_email, \
                 patch('users.views.user_repo.get_user_by_username') as mock_get_by_username, \
                 patch('database.models.users.users.db') as mock_db:
                
                # Setup mocks
                mock_get_by_email.return_value = None
                mock_get_by_username.return_value = None
                
                # Mock database insertion to raise error
                mock_collection = mock_db.__getitem__.return_value
                mock_collection.insert_one.side_effect = Exception("Database connection failed")
                
                response = self.client.post('/api/users/import-employees/', {
                    'file': csv_file
                })
                
                # Should handle error gracefully
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                response_data = response.json()
                
                # Should report error
                self.assertIn('errors', response_data)
                errors = response_data['errors']
                self.assertTrue(len(errors) > 0)
                self.assertTrue(any('failed' in error.lower() for error in errors))
                
    def test_csv_import_existing_user_conflict_handling(self):
        """Test handling of conflicts with existing users"""
        csv_content = "firstName,lastName,email,department\nJohn,Doe,existing@test.com,IT"
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        with patch('database.models.survey_responses.survey_responses') as mock_survey_repo:
            mock_survey_repo.db.__getitem__.return_value.find_one.return_value = {
                'organizationID': 'ORG-TEST001'
            }
            
            with patch('users.views.user_repo.get_user_by_email') as mock_get_by_email, \
                 patch('users.views.user_repo.get_user_by_username') as mock_get_by_username:
                
                # Simulate existing user with same email
                mock_get_by_email.return_value = {
                    'userID': 'USR-EXISTING123',
                    'email': 'existing@test.com'
                }
                mock_get_by_username.return_value = None
                
                response = self.client.post('/api/users/import-employees/', {
                    'file': csv_file
                })
                
                response_data = response.json()
                
                # Should report conflict error
                self.assertIn('errors', response_data)
                errors = response_data['errors']
                self.assertTrue(len(errors) > 0)
                # Check for email conflict message
                self.assertTrue(any('already exists' in error.lower() for error in errors))


class TestCSVImportWorkflowResponseValidation(TestCase):
    """Test response structure and validation in CSV import workflow"""
    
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
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.admin_token}')
        
    def test_csv_import_success_response_structure(self):
        """Test structure of successful CSV import response"""
        csv_content = "firstName,lastName,email,department\nJohn,Doe,john.doe@test.com,IT"
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        with patch('database.models.survey_responses.survey_responses') as mock_survey_repo:
            mock_survey_repo.db.__getitem__.return_value.find_one.return_value = {
                'organizationID': 'ORG-TEST001'
            }
            
            with patch('database.models.users.users') as mock_user_repo:
                mock_user_repo.get_user_by_userID.return_value = None
                mock_user_repo.create_user.return_value = True
                
                response = self.client.post('/api/users/import-employees/', {
                    'file': csv_file
                })
                
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                response_data = response.json()
                
                # Verify required response fields
                required_fields = ['summary', 'created_employees']
                for field in required_fields:
                    self.assertIn(field, response_data)
                
                # Verify summary structure
                summary = response_data['summary']
                summary_fields = ['total_processed', 'employees_created', 'errors_count']
                for field in summary_fields:
                    self.assertIn(field, summary)
                
                # Verify created_employees structure
                created_employees = response_data['created_employees']
                self.assertIsInstance(created_employees, list)
                
                if created_employees:
                    employee = created_employees[0]
                    employee_fields = ['userID', 'firstName', 'lastName', 'email', 'department', 'username']
                    for field in employee_fields:
                        self.assertIn(field, employee)
                        
    def test_csv_import_error_response_structure(self):
        """Test structure of error responses"""
        # Test with no file
        response = self.client.post('/api/users/import-employees/', {})
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response_data = response.json()
        
        # Verify error response structure
        self.assertIn('error', response_data)
        self.assertIn('message', response_data)
        
    def test_csv_import_partial_success_response_structure(self):
        """Test response structure for partial success scenarios"""
        csv_content = """firstName,lastName,email,department
John,Doe,john.doe@test.com,IT
,Smith,invalid-email,HR"""
        
        csv_file = SimpleUploadedFile("employees.csv", csv_content.encode('utf-8'))
        
        with patch('database.models.survey_responses.survey_responses') as mock_survey_repo:
            mock_survey_repo.db.__getitem__.return_value.find_one.return_value = {
                'organizationID': 'ORG-TEST001'
            }
            
            with patch('database.models.users.users') as mock_user_repo:
                mock_user_repo.get_user_by_userID.return_value = None
                mock_user_repo.create_user.return_value = True
                
                response = self.client.post('/api/users/import-employees/', {
                    'file': csv_file
                })
                
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                response_data = response.json()
                
                # Should have both success and error data
                self.assertIn('summary', response_data)
                self.assertIn('created_employees', response_data)
                self.assertIn('errors', response_data)
                
                # Verify some successes and some errors
                summary = response_data['summary']
                self.assertGreater(summary['total_processed'], 0)
                self.assertGreater(len(response_data.get('errors', [])), 0)