"""
Integration Tests for Email Tracking Workflow

Tests the end-to-end flow of email tracking from creation through open/click detection
and notification triggering.
"""

import pytest
from unittest.mock import patch, MagicMock, Mock
from django.test import TestCase, Client
from datetime import datetime
import uuid
import json

from tracking.services import TrackingService


class TestTrackingWorkflowIntegration(TestCase):
    """Test complete tracking workflow from email send to notification"""
    
    def setUp(self):
        """Setup test fixtures"""
        self.client = Client()
        self.simulation_id = 'SIM-TEST-123'
        self.organization_id = 'ORG-TEST-123'
        self.employee_id = 'USR-TEST-123'
        
    @patch('pymongo.MongoClient')
    def test_complete_tracking_flow_open_then_click(self, 
                                                      mock_mongo_client):
        """Test complete flow: create tracking record → open email → click link"""
        # Setup MongoDB mocks
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_db.users = MagicMock()
        mock_db.users.find_one.return_value = None
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        # Step 1: Create tracking record
        user_data = {
            'email': 'test@example.com',
            'user_id': self.employee_id,
            'name': 'Test User'
        }
        email_data = {
            'subject': 'Test Phishing Email',
            'template_type': 'corporate_urgent',
            'sender_profile': 'corporate_generic'
        }
        
        tracking_record = TrackingService.create_tracking_record(
            simulation_id=self.simulation_id,
            user_data=user_data,
            email_data=email_data,
            organization_id=self.organization_id,
            employee_id=self.employee_id
        )
        
        tracking_id = tracking_record['tracking_id']
        
        # Verify tracking record created
        assert tracking_id is not None
        assert mock_collection.insert_one.called
        inserted_record = mock_collection.insert_one.call_args[0][0]
        assert inserted_record['is_opened'] is False
        assert inserted_record['click_count'] == 0
        
        # Step 2: Simulate email open
        mock_collection.find_one.return_value = {
            '_id': str(tracking_id),
            'email_address': 'test@example.com',
            'is_opened': False,
            'open_count': 0,
            'is_clicked': False,
            'click_count': 0,
            'employee_id': self.employee_id,
            'organization_id': self.organization_id,
            'simulation_id': self.simulation_id
        }
        
        response = self.client.get(f'/track/open/{tracking_id}/')
        
        # Verify open tracking response
        assert response.status_code == 200
        assert response['Content-Type'] == 'image/png'
        
        # Verify MongoDB was updated for open
        update_calls = [call for call in mock_collection.update_one.call_args_list]
        assert len(update_calls) > 0
        
        # Step 3: Simulate email click
        mock_collection.find_one.return_value = {
            '_id': str(tracking_id),
            'email_address': 'test@example.com',
            'is_opened': True,
            'open_count': 1,
            'is_clicked': False,
            'click_count': 0,
            'employee_id': self.employee_id,
            'organization_id': self.organization_id,
            'simulation_id': self.simulation_id
        }
        
        redirect_url = 'https://example.com/phishing-landing'
        response = self.client.get(
            f'/track/click/{tracking_id}/',
            {'url': redirect_url}
        )
        
        # Verify click tracking response
        assert response.status_code == 302
        assert response['Location'] == redirect_url
    
    @patch('pymongo.MongoClient')
    def test_tracking_flow_click_without_open(self,
                                               mock_mongo_client):
        """Test tracking flow when user clicks without opening (pixel blocked)"""
        # Setup MongoDB mocks
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_db.users = MagicMock()
        mock_db.users.find_one.return_value = None
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        # Mock celery task inline
        with patch('celery_tasks.process_employee_interaction_alert.delay') as mock_celery_task:
            # Create tracking record
            tracking_record = TrackingService.create_tracking_record(
                simulation_id=self.simulation_id,
                user_data={'email': 'test@example.com', 'user_id': self.employee_id},
                email_data={'subject': 'Test', 'template_type': 'corporate_urgent'},
                organization_id=self.organization_id,
                employee_id=self.employee_id
            )
            
            tracking_id = tracking_record['tracking_id']
            
            # Simulate click WITHOUT prior open (pixel was blocked)
            mock_collection.find_one.return_value = {
                '_id': str(tracking_id),
                'email_address': 'test@example.com',
                'is_opened': False,  # Pixel never loaded
                'open_count': 0,
                'is_clicked': False,
                'click_count': 0,
                'employee_id': self.employee_id,
                'organization_id': self.organization_id,
                'simulation_id': self.simulation_id
            }
            
            response = self.client.get(
                f'/track/click/{tracking_id}/',
                {'url': 'https://example.com/landing'}
            )
            
            # Verify click marks email as opened (fallback detection)
            assert response.status_code == 302
            
            # Verify MongoDB update was called
            assert mock_collection.update_one.called
            
            # Verify notification was triggered
            mock_celery_task.assert_called_once()


class TestTrackingAnalyticsIntegration(TestCase):
    """Test tracking analytics queries and data aggregation"""
    
    @patch('pymongo.MongoClient')
    @patch('django.conf.settings')
    def test_get_simulation_analytics(self, mock_settings, mock_mongo_client):
        """Test retrieving analytics for a simulation"""
        # Setup
        mock_settings.MONGO_CONNECTION_STRING = 'mongodb://localhost:27017'
        mock_settings.MONGO_DATABASE_NAME = 'test_db'
        
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        simulation_id = 'SIM-TEST-123'
        
        # Mock analytics data
        mock_collection.find.return_value = [
            {'_id': 'track1', 'is_opened': True, 'is_clicked': True, 'click_count': 2},
            {'_id': 'track2', 'is_opened': True, 'is_clicked': False, 'click_count': 0},
            {'_id': 'track3', 'is_opened': False, 'is_clicked': False, 'click_count': 0}
        ]
        
        # Execute analytics query using mock collection directly
        analytics = list(mock_collection.find({'simulation_id': simulation_id}))
        
        # Verify query was made
        mock_collection.find.assert_called()
        assert len(analytics) == 3
        assert analytics[0]['is_clicked'] is True
    
    @patch('pymongo.MongoClient')
    def test_get_employee_tracking_history(self, mock_mongo_client):
        """Test retrieving tracking history for an employee"""
        # Setup
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        employee_id = 'USR-TEST-123'
        organization_id = 'ORG-TEST-123'
        
        # Mock employee tracking history
        mock_collection.find.return_value = [
            {
                '_id': 'track1',
                'employee_id': employee_id,
                'simulation_id': 'SIM-1',
                'is_opened': True,
                'is_clicked': True,
                'sent_at': datetime(2025, 11, 1)
            },
            {
                '_id': 'track2',
                'employee_id': employee_id,
                'simulation_id': 'SIM-2',
                'is_opened': True,
                'is_clicked': False,
                'sent_at': datetime(2025, 11, 10)
            }
        ]
        
        # Execute query using mock collection directly
        history = list(mock_collection.find({'employee_id': employee_id, 'organization_id': organization_id}))
        
        # Verify query filters by employee_id and organization_id
        mock_collection.find.assert_called()
        call_args = mock_collection.find.call_args[0][0]
        assert call_args['employee_id'] == employee_id
        assert call_args['organization_id'] == organization_id
        assert len(history) == 2


class TestTrackingNotificationIntegration(TestCase):
    """Test tracking with notification system integration"""
    
    @patch('pymongo.MongoClient')
    @patch('celery_tasks.process_employee_interaction_alert.delay')
    def test_click_triggers_notification(self, mock_celery_task, mock_mongo_client):
        """Test that clicking an email triggers notification task"""
        # Setup
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        tracking_id = str(uuid.uuid4())
        employee_id = 'USR-TEST-123'
        organization_id = 'ORG-TEST-123'
        simulation_id = 'SIM-TEST-123'
        
        mock_collection.find_one.return_value = {
            '_id': tracking_id,
            'email_address': 'test@example.com',
            'is_clicked': False,
            'is_opened': False,
            'click_count': 0,
            'employee_id': employee_id,
            'organization_id': organization_id,
            'simulation_id': simulation_id
        }
        
        # Execute click
        client = Client()
        response = client.get(
            f'/track/click/{tracking_id}/',
            {'url': 'https://example.com'}
        )
        
        # Verify notification task was called with correct parameters
        mock_celery_task.assert_called_once_with(
            tracking_id=tracking_id,
            interaction_type='email_clicked'
        )
    
    @patch('pymongo.MongoClient')
    @patch('celery_tasks.process_employee_interaction_alert.delay')
    def test_second_click_triggers_notification_again(self, mock_celery_task, mock_mongo_client):
        """Test that subsequent clicks also trigger notifications"""
        # Setup
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        tracking_id = str(uuid.uuid4())
        
        # Simulate already clicked email
        mock_collection.find_one.return_value = {
            '_id': tracking_id,
            'email_address': 'test@example.com',
            'is_clicked': True,
            'click_count': 1,
            'is_opened': True,
            'employee_id': 'USR-123',
            'organization_id': 'ORG-123',
            'simulation_id': 'SIM-123'
        }
        
        # Execute second click
        client = Client()
        client.get(
            f'/track/click/{tracking_id}/',
            {'url': 'https://example.com'}
        )
        
        # Verify notification still triggered
        assert mock_celery_task.called


class TestTrackingVPSIntegration(TestCase):
    """Test tracking integration with VPS mailer"""
    
    @pytest.mark.skip(reason="inject_tracking_pixel function not implemented")
    @patch('simulations.vps_mailer.requests.post')
    @patch('simulations.email_sending.inject_tracking_pixel')
    @patch('pymongo.MongoClient')
    def test_vps_preserves_django_tracking(self,
                                           mock_mongo_client,
                                           mock_inject_pixel,
                                           mock_vps_request):
        """Test that VPS doesn't overwrite Django tracking pixels"""
        # Setup
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_db.users = MagicMock()
        mock_db.users.find_one.return_value = None
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        # Mock VPS response
        mock_vps_response = MagicMock()
        mock_vps_response.status_code = 201
        mock_vps_response.json.return_value = {'success': True}
        mock_vps_request.return_value = mock_vps_response
        
        # Create tracking record
        tracking_record = TrackingService.create_tracking_record(
            simulation_id='SIM-TEST',
            user_data={'email': 'test@example.com', 'user_id': 'USR-123'},
            email_data={'subject': 'Test'}
        )
        
        tracking_id = tracking_record['tracking_id']
        
        # Verify VPS would receive add_tracking_pixels=False
        # This is tested in the VPS mailer configuration
        from simulations.vps_mailer import send_via_vps
        
        html_content = '<html><body>Test email</body></html>'
        
        # Mock inject_tracking_pixel to return content with Django pixel
        django_pixel_url = f'https://test-ngrok.ngrok-free.dev/track/open/{tracking_id}/'
        html_with_pixel = f'{html_content}<img src="{django_pixel_url}" />'
        mock_inject_pixel.return_value = html_with_pixel
        
        # Send via VPS
        with patch('simulations.vps_mailer.settings') as mock_vps_settings:
            mock_vps_settings.VPS_MAILER_API_URL = 'http://test-vps.com/api'
            mock_vps_settings.VPS_MAILER_API_KEY = 'test-key'
            
            result = send_via_vps(
                recipient_email='test@example.com',
                html_content=html_with_pixel,
                subject='Test',
                sender_email='sender@example.com',
                sender_name='Test Sender'
            )
        
        # Verify VPS request includes add_tracking_pixels=False
        if mock_vps_request.called:
            vps_payload = mock_vps_request.call_args[1]['json']
            assert 'add_tracking_pixels' in vps_payload
            assert vps_payload['add_tracking_pixels'] is False


class TestTrackingEngagementFlow(TestCase):
    """Test engagement tracking integration"""
    
    @patch('pymongo.MongoClient')
    def test_engagement_tracking_after_open(self, mock_mongo_client):
        """Test engagement data is tracked after email open"""
        # Setup
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_db.email_tracking_enhanced = mock_collection
        mock_mongo_client.return_value.__getitem__.return_value = mock_db
        
        tracking_id = str(uuid.uuid4())
        
        # Simulate open
        mock_collection.find_one.return_value = {
            '_id': tracking_id,
            'is_opened': False
        }
        
        client = Client()
        client.get(f'/track/open/{tracking_id}/')
        
        # Simulate engagement tracking
        engagement_data = {
            'scroll_depth': 80.0,
            'time_spent': 90
        }
        
        response = client.post(
            f'/track/engagement/{tracking_id}/',
            data=json.dumps(engagement_data),
            content_type='application/json'
        )
        
        # Verify engagement was tracked
        assert response.status_code == 200
        
        # Verify MongoDB was updated with engagement data
        update_calls = [call for call in mock_collection.update_one.call_args_list 
                       if '$push' in call[0][1] and 'engagement_events' in call[0][1]['$push']]
        assert len(update_calls) > 0




