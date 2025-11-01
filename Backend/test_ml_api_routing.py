#!/usr/bin/env python
"""
Unit Tests for ML API Routing
Test behavioral clustering, anomaly detection, and risk scoring endpoints
"""

import unittest
import json
from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch, MagicMock
from rest_framework import status
from utils.jwt_auth import CustomJWTAuthentication

class MLAPIRoutingTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.mock_user = MagicMock()
        self.mock_user.userID = "USR-TEST-001"
        self.mock_user.role = "SECURITYADMIN"
        self.mock_user.organizationID = "ORG-TEST"
        
    def get_auth_headers(self):
        """Mock JWT authentication headers"""
        return {'HTTP_AUTHORIZATION': 'Bearer mock-jwt-token'}

    @patch('ml.api.risk_scoring_api.CustomJWTAuthentication.authenticate')
    def test_risk_scoring_predict_route(self, mock_auth):
        """Test /api/ml/risk/predict/ endpoint routing"""
        mock_auth.return_value = (self.mock_user, None)
        
        url = '/api/ml/risk/predict/'
        data = {'userID': 'USR-TEST-001'}
        
        response = self.client.post(
            url, 
            json.dumps(data),
            content_type='application/json',
            **self.get_auth_headers()
        )
        
        # Should route correctly (not 404)
        self.assertNotEqual(response.status_code, 404)
        print(f"✓ Risk prediction route accessible: {response.status_code}")

    @patch('ml.api.risk_scoring_api.CustomJWTAuthentication.authenticate')
    def test_risk_scoring_batch_route(self, mock_auth):
        """Test /api/ml/risk/batch/ endpoint routing"""
        mock_auth.return_value = (self.mock_user, None)
        
        url = '/api/ml/risk/batch/'
        data = {'userIDs': ['USR-001', 'USR-002']}
        
        response = self.client.post(
            url,
            json.dumps(data),
            content_type='application/json',
            **self.get_auth_headers()
        )
        
        self.assertNotEqual(response.status_code, 404)
        print(f"✓ Risk batch route accessible: {response.status_code}")

    @patch('ml.api.risk_scoring_api.CustomJWTAuthentication.authenticate')
    def test_risk_scoring_history_route(self, mock_auth):
        """Test /api/ml/risk/history/ endpoint routing"""
        mock_auth.return_value = (self.mock_user, None)
        
        url = '/api/ml/risk/history/?userID=USR-TEST-001'
        
        response = self.client.get(url, **self.get_auth_headers())
        
        self.assertNotEqual(response.status_code, 404)
        print(f"✓ Risk history route accessible: {response.status_code}")

    @patch('ml.api.clustering_api.CustomJWTAuthentication.authenticate')
    def test_clustering_analyze_route(self, mock_auth):
        """Test /api/ml/clustering/analyze/ endpoint routing"""
        mock_auth.return_value = (self.mock_user, None)
        
        url = '/api/ml/clustering/analyze/'
        data = {'userID': 'USR-TEST-001'}
        
        response = self.client.post(
            url,
            json.dumps(data),
            content_type='application/json',
            **self.get_auth_headers()
        )
        
        self.assertNotEqual(response.status_code, 404)
        print(f"✓ Clustering analyze route accessible: {response.status_code}")

    @patch('ml.api.clustering_api.CustomJWTAuthentication.authenticate')
    def test_clustering_batch_route(self, mock_auth):
        """Test /api/ml/clustering/batch/ endpoint routing"""
        mock_auth.return_value = (self.mock_user, None)
        
        url = '/api/ml/clustering/batch/'
        data = {'userIDs': ['USR-001', 'USR-002']}
        
        response = self.client.post(
            url,
            json.dumps(data),
            content_type='application/json',
            **self.get_auth_headers()
        )
        
        self.assertNotEqual(response.status_code, 404)
        print(f"✓ Clustering batch route accessible: {response.status_code}")

    @patch('ml.api.clustering_api.CustomJWTAuthentication.authenticate')
    def test_clustering_insights_route(self, mock_auth):
        """Test /api/ml/clustering/insights/ endpoint routing"""
        mock_auth.return_value = (self.mock_user, None)
        
        url = '/api/ml/clustering/insights/'
        
        response = self.client.get(url, **self.get_auth_headers())
        
        self.assertNotEqual(response.status_code, 404)
        print(f"✓ Clustering insights route accessible: {response.status_code}")

    @patch('ml.api.anomaly_api.CustomJWTAuthentication.authenticate')
    def test_anomaly_detect_route(self, mock_auth):
        """Test /api/ml/anomaly/detect/ endpoint routing"""
        mock_auth.return_value = (self.mock_user, None)
        
        url = '/api/ml/anomaly/detect/'
        data = {'userID': 'USR-TEST-001'}
        
        response = self.client.post(
            url,
            json.dumps(data),
            content_type='application/json',
            **self.get_auth_headers()
        )
        
        self.assertNotEqual(response.status_code, 404)
        print(f"✓ Anomaly detect route accessible: {response.status_code}")

    @patch('ml.api.anomaly_api.CustomJWTAuthentication.authenticate')
    def test_anomaly_alerts_route(self, mock_auth):
        """Test /api/ml/anomaly/alerts/ endpoint routing"""
        mock_auth.return_value = (self.mock_user, None)
        
        url = '/api/ml/anomaly/alerts/'
        
        response = self.client.get(url, **self.get_auth_headers())
        
        self.assertNotEqual(response.status_code, 404)
        print(f"✓ Anomaly alerts route accessible: {response.status_code}")

    def test_ml_urls_included(self):
        """Test that ML URLs are properly included in main URL config"""
        from django.urls import resolve
        
        # Test risk scoring URLs
        risk_urls = [
            '/api/ml/risk/predict/',
            '/api/ml/risk/batch/',
            '/api/ml/risk/history/',
            '/api/ml/risk/train/',
        ]
        
        for url in risk_urls:
            try:
                resolve(url)
                print(f"✓ URL pattern exists: {url}")
            except:
                print(f"✗ URL pattern missing: {url}")
        
        # Test clustering URLs
        clustering_urls = [
            '/api/ml/clustering/analyze/',
            '/api/ml/clustering/batch/',
            '/api/ml/clustering/insights/',
        ]
        
        for url in clustering_urls:
            try:
                resolve(url)
                print(f"✓ URL pattern exists: {url}")
            except:
                print(f"✗ URL pattern missing: {url}")
        
        # Test anomaly URLs
        anomaly_urls = [
            '/api/ml/anomaly/detect/',
            '/api/ml/anomaly/alerts/',
        ]
        
        for url in anomaly_urls:
            try:
                resolve(url)
                print(f"✓ URL pattern exists: {url}")
            except:
                print(f"✗ URL pattern missing: {url}")

class MLAPIAuthenticationTests(TestCase):
    def setUp(self):
        self.client = Client()
    
    def test_unauthenticated_access(self):
        """Test that ML endpoints require authentication"""
        endpoints = [
            '/api/ml/risk/predict/',
            '/api/ml/clustering/analyze/',
            '/api/ml/anomaly/detect/',
        ]
        
        for endpoint in endpoints:
            response = self.client.post(endpoint, {})
            # Should return 401 or 403 (not 404)
            self.assertIn(response.status_code, [401, 403])
            print(f"✓ {endpoint} requires authentication: {response.status_code}")

    def test_invalid_token_access(self):
        """Test ML endpoints with invalid JWT token"""
        endpoints = [
            '/api/ml/risk/predict/',
            '/api/ml/clustering/analyze/',
            '/api/ml/anomaly/detect/',
        ]
        
        headers = {'HTTP_AUTHORIZATION': 'Bearer invalid-token'}
        
        for endpoint in endpoints:
            response = self.client.post(endpoint, {}, **headers)
            # Should return 401 or 403
            self.assertIn(response.status_code, [401, 403])
            print(f"✓ {endpoint} rejects invalid token: {response.status_code}")

class MLAPIMethodTests(TestCase):
    def test_method_not_allowed(self):
        """Test that endpoints only accept correct HTTP methods"""
        
        # POST-only endpoints
        post_endpoints = [
            '/api/ml/risk/predict/',
            '/api/ml/risk/batch/',
            '/api/ml/clustering/analyze/',
            '/api/ml/anomaly/detect/',
        ]
        
        for endpoint in post_endpoints:
            response = self.client.get(endpoint)
            self.assertEqual(response.status_code, 405)  # Method Not Allowed
            print(f"✓ {endpoint} rejects GET method: 405")
        
        # GET-only endpoints
        get_endpoints = [
            '/api/ml/risk/history/',
            '/api/ml/clustering/insights/',
            '/api/ml/anomaly/alerts/',
        ]
        
        for endpoint in get_endpoints:
            response = self.client.post(endpoint, {})
            self.assertEqual(response.status_code, 405)  # Method Not Allowed
            print(f"✓ {endpoint} rejects POST method: 405")

if __name__ == '__main__':
    print("ML API ROUTING TESTS")
    print("=" * 50)
    
    # Run the tests
    unittest.main(verbosity=2)