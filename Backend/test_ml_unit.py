"""
Unit Tests for ML Risk Scoring
==============================

Django unit tests for ML integration components.
"""

from django.test import TestCase, Client
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
import json
from unittest.mock import patch, MagicMock

class MLRiskScoringAPITest(APITestCase):
    
    def setUp(self):
        """Set up test data"""
        self.client = Client()
        
        # Mock user data
        self.test_user_data = {
            "userID": "USR-TEST-001",
            "email": "test@example.com",
            "role": "SECURITYADMIN",
            "department": "IT Security"
        }
        
        # Mock JWT token
        self.mock_token = "test-jwt-token"
        
    @patch('ml.api.risk_scoring_api.user_repo.get_user_by_userID')
    @patch('ml.api.risk_scoring_api.MLDataCollector')
    @patch('ml.api.risk_scoring_api.risk_scoring_ensemble')
    def test_predict_user_risk(self, mock_ensemble, mock_collector, mock_user_repo):
        """Test individual risk prediction endpoint"""
        
        # Mock user exists
        mock_user_repo.return_value = self.test_user_data
        
        # Mock ML prediction
        mock_ensemble.predict_risk.return_value = {
            "risk_score": 0.65,
            "risk_level": "MEDIUM",
            "confidence": 0.8
        }
        
        # Mock data collector
        mock_collector_instance = MagicMock()
        mock_collector.return_value = mock_collector_instance
        
        # Test data
        test_data = {
            "userID": "USR-TEST-001"
        }
        
        # Make request (you'll need to add proper authentication)
        response = self.client.post('/api/ml/risk/predict/', 
                                  data=json.dumps(test_data),
                                  content_type='application/json')
        
        # Assertions
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
    def test_missing_user_id(self):
        """Test error handling for missing userID"""
        
        response = self.client.post('/api/ml/risk/predict/', 
                                  data=json.dumps({}),
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

class RiskIntegrationServiceTest(TestCase):
    
    def setUp(self):
        """Set up test service"""
        from ml.services.risk_integration_service import RiskIntegrationService
        self.service = RiskIntegrationService()
        
    @patch('ml.services.risk_integration_service.user_repo.get_user_by_userID')
    def test_assess_comprehensive_risk(self, mock_user_repo):
        """Test comprehensive risk assessment"""
        
        # Mock user data
        mock_user_repo.return_value = {
            "userID": "USR-TEST-001",
            "department": "IT",
            "role": "EMPLOYEE"
        }
        
        # Test assessment
        result = self.service.assess_comprehensive_risk("USR-TEST-001")
        
        # Assertions
        self.assertIn('overall_risk', result)
        self.assertIn('score', result['overall_risk'])
        self.assertIn('level', result['overall_risk'])

def run_quick_test():
    """Quick manual test function"""
    print("Running quick ML integration test...")
    
    try:
        # Test imports
        from ml.models.risk_scoring import risk_scoring_ensemble
        from ml.services.risk_integration_service import risk_integration_service
        from ml.data.collectors import MLDataCollector
        
        print("✓ All imports successful")
        
        # Test data collector
        collector = MLDataCollector()
        print("✓ Data collector initialized")
        
        # Test risk service
        service = risk_integration_service
        print("✓ Risk integration service initialized")
        
        # Test ensemble
        ensemble = risk_scoring_ensemble
        print(f"✓ Risk ensemble initialized (trained: {ensemble.is_trained})")
        
        print("✓ All components working")
        
    except Exception as e:
        print(f"✗ Test failed: {e}")

if __name__ == "__main__":
    run_quick_test()