"""
Unit Tests for Tracking Service

Tests the TrackingService class methods for creating and managing
email tracking records in MongoDB.
"""

import pytest
from unittest.mock import patch, MagicMock, Mock
from datetime import datetime
import uuid

from tracking.services import TrackingService


class TestTrackingServiceCreateRecord:
    """Test TrackingService.create_tracking_record method"""
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    def test_create_tracking_record_success(self, mock_settings, mock_mongo_client):
        """Test successful tracking record creation"""
        # Setup
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        simulation_id = 'SIM-TEST-123'
        user_data = {
            'email': 'test@example.com',
            'user_id': 'USR-123',
            'name': 'Test User'
        }
        email_data = {
            'subject': 'Test Email',
            'template_type': 'corporate_urgent',
            'sender_profile': 'corporate_generic'
        }
        organization_id = 'ORG-123'
        employee_id = 'USR-123'
        
        # Execute
        result = TrackingService.create_tracking_record(
            simulation_id=simulation_id,
            user_data=user_data,
            email_data=email_data,
            organization_id=organization_id,
            employee_id=employee_id
        )
        
        # Assert
        assert result is not None
        assert 'tracking_id' in result
        assert result['_id'] == result['tracking_id']
        assert result['simulation_id'] == simulation_id
        assert result['email_address'] == 'test@example.com'
        assert result['organization_id'] == organization_id
        assert result['employee_id'] == employee_id
        
        # Verify MongoDB insert was called
        mock_collection.insert_one.assert_called_once()
        inserted_record = mock_collection.insert_one.call_args[0][0]
        assert inserted_record['is_opened'] is False
        assert inserted_record['click_count'] == 0
        assert 'click_events' in inserted_record
        assert 'engagement_events' in inserted_record
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    def test_create_tracking_record_without_optional_fields(self, mock_settings, mock_mongo_client):
        """Test tracking record creation without organization_id and employee_id"""
        # Setup
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        # Execute
        result = TrackingService.create_tracking_record(
            simulation_id='SIM-TEST',
            user_data={'email': 'test@example.com', 'user_id': 'USR-123'},
            email_data={'subject': 'Test', 'template_type': 'corporate_urgent'}
        )
        
        # Assert
        assert result is not None
        inserted_record = mock_collection.insert_one.call_args[0][0]
        assert inserted_record['organization_id'] is None
        assert inserted_record['employee_id'] == 'USR-123'  # Falls back to user_id
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    @patch('tracking.services.logging')
    def test_create_tracking_record_handles_exception(self, mock_logging, mock_settings, mock_mongo_client):
        """Test tracking record creation handles MongoDB exceptions"""
        # Setup
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_collection.insert_one.side_effect = Exception('Database error')
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        # Execute
        result = TrackingService.create_tracking_record(
            simulation_id='SIM-TEST',
            user_data={'email': 'test@example.com'},
            email_data={'subject': 'Test'}
        )
        
        # Assert
        assert result is None
        mock_logging.error.assert_called_once()
        assert 'Failed to create tracking record' in str(mock_logging.error.call_args)
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    def test_tracking_id_is_uuid_format(self, mock_settings, mock_mongo_client):
        """Test that generated tracking IDs are valid UUIDs"""
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        result = TrackingService.create_tracking_record(
            simulation_id='SIM-TEST',
            user_data={'email': 'test@example.com'},
            email_data={'subject': 'Test'}
        )
        
        if result:
            # Verify it's a valid UUID string
            tracking_id = result['tracking_id']
            uuid.UUID(tracking_id)  # Will raise ValueError if invalid


class TestTrackingServiceRecordStructure:
    """Test the structure of created tracking records"""
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    def test_tracking_record_has_all_required_fields(self, mock_settings, mock_mongo_client):
        """Test that tracking record contains all required fields"""
        # Setup
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        # Execute
        result = TrackingService.create_tracking_record(
            simulation_id='SIM-TEST',
            user_data={'email': 'test@example.com', 'user_id': 'USR-123', 'name': 'Test User'},
            email_data={'subject': 'Test', 'template_type': 'corporate_urgent', 'sender_profile': 'corporate_generic'},
            organization_id='ORG-123',
            employee_id='USR-123'
        )
        
        # Assert required fields
        required_fields = [
            '_id', 'simulation_id', 'email_address', 'user_id', 'employee_id',
            'organization_id', 'name', 'subject', 'template_type', 'sender_profile',
            'sent_at', 'is_opened', 'open_count', 'is_clicked', 'click_count',
            'first_opened_at', 'last_opened_at', 'first_clicked_at', 'last_clicked_at',
            'total_read_time_seconds', 'events', 'click_events', 'engagement_events'
        ]
        
        inserted_record = mock_collection.insert_one.call_args[0][0]
        for field in required_fields:
            assert field in inserted_record, f"Missing required field: {field}"
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    def test_tracking_record_initial_values(self, mock_settings, mock_mongo_client):
        """Test that tracking record has correct initial values"""
        # Setup
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        # Execute
        TrackingService.create_tracking_record(
            simulation_id='SIM-TEST',
            user_data={'email': 'test@example.com'},
            email_data={'subject': 'Test'}
        )
        
        # Assert initial values
        inserted_record = mock_collection.insert_one.call_args[0][0]
        assert inserted_record['is_opened'] is False
        assert inserted_record['open_count'] == 0
        assert inserted_record['is_clicked'] is False
        assert inserted_record['click_count'] == 0
        assert inserted_record['total_read_time_seconds'] == 0
        assert inserted_record['first_opened_at'] is None
        assert inserted_record['last_opened_at'] is None
        assert inserted_record['first_clicked_at'] is None
        assert inserted_record['last_clicked_at'] is None
        assert isinstance(inserted_record['events'], list)
        assert isinstance(inserted_record['click_events'], list)
        assert isinstance(inserted_record['engagement_events'], list)


class TestTrackingServiceTimestamps:
    """Test timestamp handling in tracking records"""
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    @patch('tracking.services.datetime')
    def test_sent_at_uses_utc_time(self, mock_datetime, mock_settings, mock_mongo_client):
        """Test that sent_at timestamp uses UTC time"""
        # Setup
        mock_now = datetime(2025, 11, 21, 12, 30, 45)
        mock_datetime.utcnow.return_value = mock_now
        
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        # Execute
        TrackingService.create_tracking_record(
            simulation_id='SIM-TEST',
            user_data={'email': 'test@example.com'},
            email_data={'subject': 'Test'}
        )
        
        # Assert
        inserted_record = mock_collection.insert_one.call_args[0][0]
        assert inserted_record['sent_at'] == mock_now
        mock_datetime.utcnow.assert_called()


class TestTrackingServiceDataMapping:
    """Test data mapping from input parameters to MongoDB record"""
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    def test_user_data_mapping(self, mock_settings, mock_mongo_client):
        """Test user data is correctly mapped to tracking record"""
        # Setup
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        user_data = {
            'email': 'john.doe@example.com',
            'user_id': 'USR-JOHN-123',
            'id': 'USR-JOHN-456',  # Alternative ID
            'name': 'John Doe'
        }
        
        # Execute
        TrackingService.create_tracking_record(
            simulation_id='SIM-TEST',
            user_data=user_data,
            email_data={'subject': 'Test'}
        )
        
        # Assert
        inserted_record = mock_collection.insert_one.call_args[0][0]
        assert inserted_record['email_address'] == 'john.doe@example.com'
        assert inserted_record['user_id'] == 'USR-JOHN-123'
        assert inserted_record['name'] == 'John Doe'
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    def test_email_data_mapping(self, mock_settings, mock_mongo_client):
        """Test email data is correctly mapped to tracking record"""
        # Setup
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        email_data = {
            'subject': 'Urgent: Password Reset Required',
            'template_type': 'password_reset',
            'sender_profile': 'it_support'
        }
        
        # Execute
        TrackingService.create_tracking_record(
            simulation_id='SIM-TEST',
            user_data={'email': 'test@example.com'},
            email_data=email_data
        )
        
        # Assert
        inserted_record = mock_collection.insert_one.call_args[0][0]
        assert inserted_record['subject'] == 'Urgent: Password Reset Required'
        assert inserted_record['template_type'] == 'password_reset'
        assert inserted_record['sender_profile'] == 'it_support'
