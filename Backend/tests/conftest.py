"""
Pytest conftest.py - Test configuration and fixtures

This file runs before all tests and sets up comprehensive mocking.
"""

import pytest
from unittest.mock import patch, MagicMock


@pytest.fixture(autouse=True)
def mock_mongodb():
    """Mock MongoDB connections to prevent hanging during tests"""
    mock_client = MagicMock()
    mock_db = MagicMock()
    mock_collection = MagicMock()

    # Configure mock chain
    mock_client.return_value = mock_client
    mock_client.__getitem__.return_value = mock_db
    mock_db.__getitem__.return_value = mock_collection
    mock_db.list_collection_names.return_value = []

    # Mock database operations
    mock_collection.insert_one.return_value = MagicMock(inserted_id="mock_id_123")
    mock_collection.find_one.return_value = None
    mock_collection.update_one.return_value = MagicMock(modified_count=1)
    mock_collection.delete_one.return_value = MagicMock(deleted_count=1)

    with patch('pymongo.MongoClient', mock_client):
        yield mock_db


@pytest.fixture(autouse=True)
def mock_user_repo():
    """Mock all user repository database operations across the application"""
    with patch('users.views.user_repo') as mock_views_repo, \
         patch('users.serializers.user_repo') as mock_serializers_repo, \
         patch('utils.jwt_auth.user_repo') as mock_auth_repo:
        
        # Configure views mock (for login, etc.)
        mock_views_repo.get_user_by_email.return_value = None
        mock_views_repo.get_user_by_username.return_value = None
        mock_views_repo.get_user_by_userID.return_value = None
        mock_views_repo.create_user.return_value = {'userID': 'USR-TEST123456'}
        mock_views_repo.update_lastLogin.return_value = True
        
        # Configure serializers mock
        mock_serializers_repo.get_user_by_email.return_value = None
        mock_serializers_repo.get_user_by_username.return_value = None
        
        # Configure JWT auth mock (for profile endpoints)
        mock_auth_repo.get_user_by_userID.return_value = {
            'userID': 'USR-TEST123456',
            'email': 'john.smith@testcorp.com',
            'username': 'johnsmith',
            'firstName': 'John',
            'lastName': 'Smith',
            'role': 'SECURITYADMIN',
            'isActive': True,
            'createdAt': '2024-01-01T00:00:00Z',
            'organizationName': 'Test Corp',
            'industryType': 'Technology'
        }
        
        yield {
            'views': mock_views_repo,
            'serializers': mock_serializers_repo,
            'auth': mock_auth_repo
        }