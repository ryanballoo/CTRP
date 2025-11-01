#!/usr/bin/env python
"""
Authenticated ML API Tests
Test ML APIs with real user credentials
"""

import requests
import json

class AuthenticatedMLAPITests:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.token = None
        self.headers = {'Content-Type': 'application/json'}
        
    def login(self, email="waiz@training.com", password="StrongPass123"):
        """Login and get JWT token"""
        login_data = {
            "email": email,
            "password": password
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/users/login/",
                json=login_data,
                headers=self.headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.token = data.get('token')  # Fixed: use 'token' not 'access_token'
                self.headers['Authorization'] = f'Bearer {self.token}'
                print(f"✓ Login successful: {email}")
                print(f"  Token: {self.token[:20]}...")
                print(f"  Role: {data.get('role')}")
                return True
            else:
                print(f"✗ Login failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"✗ Login error: {e}")
            return False
    
    def test_risk_scoring_apis(self):
        """Test risk scoring APIs with authentication"""
        print("\n=== AUTHENTICATED RISK SCORING TESTS ===")
        
        # Test predict endpoint - get actual userID from login
        # First get user info to find real userID
        try:
            me_response = requests.get(
                f"{self.base_url}/api/users/me/",
                headers=self.headers,
                timeout=5
            )
            if me_response.status_code == 200:
                user_data = me_response.json()
                actual_user_id = user_data.get('userID')
                user_role = user_data.get('role')
                print(f"  Using actual userID: {actual_user_id}")
                print(f"  User role: {user_role}")
            else:
                actual_user_id = 'USR-WAIZ-001'  # fallback
        except:
            actual_user_id = 'USR-WAIZ-001'  # fallback
            
        predict_data = {'userID': actual_user_id}
        try:
            response = requests.post(
                f"{self.base_url}/api/ml/risk/predict/",
                json=predict_data,
                headers=self.headers,
                timeout=10
            )
            print(f"Risk Predict: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Success: {data.get('success')}")
                if 'prediction' in data:
                    pred = data['prediction']
                    print(f"  Risk Score: {pred.get('risk_score')}")
                    print(f"  Risk Level: {pred.get('risk_level')}")
            else:
                print(f"  Error: {response.text[:200]}")
        except Exception as e:
            print(f"  Exception: {e}")
        
        # Test my risk score endpoint
        try:
            response = requests.get(
                f"{self.base_url}/api/ml/risk/my-score/",
                headers=self.headers,
                timeout=10
            )
            print(f"My Risk Score: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Success: {data.get('success')}")
                if 'current_risk' in data and data['current_risk']:
                    risk = data['current_risk']
                    print(f"  Current Risk: {risk.get('risk_score')}/100")
                    print(f"  Level: {risk.get('risk_level')}")
            else:
                print(f"  Error: {response.text[:200]}")
        except Exception as e:
            print(f"  Exception: {e}")
        
        # Test risk history
        try:
            response = requests.get(
                f"{self.base_url}/api/ml/risk/history/?userID={actual_user_id}",
                headers=self.headers,
                timeout=10
            )
            print(f"Risk History: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Total Assessments: {data.get('total_assessments', 0)}")
            else:
                print(f"  Error: {response.text[:200]}")
        except Exception as e:
            print(f"  Exception: {e}")
    
    def test_clustering_apis(self):
        """Test clustering APIs with authentication"""
        print("\n=== AUTHENTICATED CLUSTERING TESTS ===")
        
        # Get actual userID from authenticated user
        try:
            me_response = requests.get(
                f"{self.base_url}/api/users/me/",
                headers=self.headers,
                timeout=5
            )
            if me_response.status_code == 200:
                user_data = me_response.json()
                actual_user_id = user_data.get('userID')
            else:
                actual_user_id = 'USR-WAIZ-001'  # fallback
        except:
            actual_user_id = 'USR-WAIZ-001'  # fallback
            
        # Test analyze endpoint
        analyze_data = {'userID': actual_user_id}
        try:
            response = requests.post(
                f"{self.base_url}/api/ml/clustering/analyze/",
                json=analyze_data,
                headers=self.headers,
                timeout=10
            )
            print(f"Clustering Analyze: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Success: {data.get('success')}")
                if 'cluster_analysis' in data:
                    cluster = data['cluster_analysis']
                    print(f"  Cluster ID: {cluster.get('cluster_id')}")
                    print(f"  Cluster Name: {cluster.get('cluster_name')}")
            else:
                print(f"  Error: {response.text[:200]}")
        except Exception as e:
            print(f"  Exception: {e}")
        
        # Test insights endpoint
        try:
            response = requests.get(
                f"{self.base_url}/api/ml/clustering/insights/",
                headers=self.headers,
                timeout=10
            )
            print(f"Clustering Insights: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Success: {data.get('success')}")
            else:
                print(f"  Error: {response.text[:200]}")
        except Exception as e:
            print(f"  Exception: {e}")
    
    def test_anomaly_apis(self):
        """Test anomaly detection APIs with authentication"""
        print("\n=== AUTHENTICATED ANOMALY TESTS ===")
        
        # Get actual userID from authenticated user
        try:
            me_response = requests.get(
                f"{self.base_url}/api/users/me/",
                headers=self.headers,
                timeout=5
            )
            if me_response.status_code == 200:
                user_data = me_response.json()
                actual_user_id = user_data.get('userID')
            else:
                actual_user_id = 'USR-WAIZ-001'  # fallback
        except:
            actual_user_id = 'USR-WAIZ-001'  # fallback
            
        # Test detect endpoint
        detect_data = {'userID': actual_user_id}
        try:
            response = requests.post(
                f"{self.base_url}/api/ml/anomaly/detect/",
                json=detect_data,
                headers=self.headers,
                timeout=10
            )
            print(f"Anomaly Detect: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Success: {data.get('success')}")
                if 'anomaly_detection' in data:
                    anomaly = data['anomaly_detection']
                    print(f"  Is Anomaly: {anomaly.get('is_anomaly')}")
                    print(f"  Anomaly Score: {anomaly.get('anomaly_score')}")
            else:
                print(f"  Error: {response.text[:200]}")
        except Exception as e:
            print(f"  Exception: {e}")
        
        # Test alerts endpoint
        try:
            response = requests.get(
                f"{self.base_url}/api/ml/anomaly/alerts/",
                headers=self.headers,
                timeout=10
            )
            print(f"Anomaly Alerts: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Success: {data.get('success')}")
            else:
                print(f"  Error: {response.text[:200]}")
        except Exception as e:
            print(f"  Exception: {e}")
    
    def get_allsafe_user_ids(self):
        """Get actual user IDs from AllSafe organization"""
        try:
            # Get all users endpoint (admin only)
            response = requests.get(
                f"{self.base_url}/api/users/all/",
                headers=self.headers,
                timeout=5
            )
            if response.status_code == 200:
                users = response.json()
                # Filter for AllSafe organization users
                allsafe_users = [u for u in users if u.get('organizationID') == 'ORG-ALLSAFE-001']
                user_ids = [u.get('userID') for u in allsafe_users[:3] if u.get('userID')]  # Get first 3
                print(f"  Found {len(allsafe_users)} AllSafe users, using first 3 for batch test")
                return user_ids
        except Exception as e:
            print(f"  Could not get real user IDs: {e}")
        
        # Fallback to known user IDs
        return ['USR-B34C24432DFB', 'USR-EMPLOYEE-001']
    
    def test_admin_only_endpoints(self):
        """Test admin-only endpoints (should fail for regular user)"""
        print("\n=== ADMIN-ONLY ENDPOINT TESTS ===")
        
        # Get actual AllSafe user IDs
        real_user_ids = self.get_allsafe_user_ids()
        
        # Test batch risk assessment with real user IDs
        batch_data = {
            'userIDs': real_user_ids,
            'simulationID': 'TEST-BATCH-001'
        }
        try:
            response = requests.post(
                f"{self.base_url}/api/ml/risk/batch/",
                json=batch_data,
                headers=self.headers,
                timeout=15  # Increased timeout for batch processing
            )
            print(f"Risk Batch (Admin): {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  Processed: {data.get('processed', 0)}")
                print(f"  Errors: {data.get('errors', 0)}")
                if data.get('results'):
                    print(f"  Sample Result: User {data['results'][0].get('userID')} - Risk: {data['results'][0].get('risk_level')}")
                if data.get('error_details'):
                    print(f"  Error Details: {data['error_details'][:2]}")
            elif response.status_code == 403:
                print("  ✓ Correctly blocked non-admin user")
            else:
                print(f"  Error: {response.text[:200]}")
        except Exception as e:
            print(f"  Exception: {e}")
        
        # Test model training (admin only)
        train_data = {'use_existing_data': True}
        try:
            response = requests.post(
                f"{self.base_url}/api/ml/risk/train/",
                json=train_data,
                headers=self.headers,
                timeout=10
            )
            print(f"Model Training (Admin): {response.status_code}")
            if response.status_code == 403:
                print("  ✓ Correctly blocked non-admin user")
            else:
                print(f"  ? Unexpected response: {response.text[:200]}")
        except Exception as e:
            print(f"  Exception: {e}")
    
    def test_employee_access(self):
        """Test employee account access to ML APIs"""
        print("\n=== EMPLOYEE ACCESS TESTS ===")
        
        # Test employee login
        employee_tester = AuthenticatedMLAPITests()
        if employee_tester.login("trainingemployee102@training.com", "StrongPass123!"):
            print("✓ Employee login successful")
            
            # Test employee access to my-score (should work)
            try:
                response = requests.get(
                    f"{self.base_url}/api/ml/risk/my-score/",
                    headers=employee_tester.headers,
                    timeout=10
                )
                print(f"Employee My Risk Score: {response.status_code}")
                if response.status_code == 200:
                    data = response.json()
                    print(f"  Success: {data.get('success')}")
                else:
                    print(f"  Error: {response.text[:200]}")
            except Exception as e:
                print(f"  Exception: {e}")
            
            # Test employee access to admin endpoint (should fail)
            try:
                response = requests.post(
                    f"{self.base_url}/api/ml/risk/batch/",
                    json={'userIDs': ['USR-001']},
                    headers=employee_tester.headers,
                    timeout=10
                )
                print(f"Employee Batch Access: {response.status_code}")
                if response.status_code == 403:
                    print("  ✓ Correctly blocked employee from admin endpoint")
                else:
                    print(f"  ? Unexpected response: {response.status_code}")
            except Exception as e:
                print(f"  Exception: {e}")
        else:
            print("✗ Employee login failed")
    
    def run_all_tests(self):
        """Run all authenticated tests"""
        print("AUTHENTICATED ML API TESTS")
        print("=" * 50)
        
        # Login first
        if not self.login():
            print("Cannot proceed without authentication")
            return False
        
        # Run all test suites
        self.test_risk_scoring_apis()
        self.test_clustering_apis()
        self.test_anomaly_apis()
        self.test_admin_only_endpoints()
        self.test_employee_access()
        
        print("\n" + "=" * 50)
        print("AUTHENTICATED TESTS COMPLETED")
        return True

def main():
    """Main test runner"""
    tester = AuthenticatedMLAPITests()
    tester.run_all_tests()

if __name__ == '__main__':
    main()