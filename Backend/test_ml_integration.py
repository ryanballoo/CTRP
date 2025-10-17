"""
ML Integration Testing Script
============================

Test the ML risk scoring API endpoints and integration.
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8000"
ADMIN_TOKEN = None  # Will be set after login

def login_admin():
    """Login as admin to get JWT token"""
    global ADMIN_TOKEN
    
    login_data = {
        "email": "admin@123.com",  # Replace with actual admin email
        "password": "StrongPass123"         # Replace with actual admin password
    }
    
    response = requests.post(f"{BASE_URL}/api/users/login/", json=login_data)
    if response.status_code == 200:
        ADMIN_TOKEN = response.json()["token"]
        print("✓ Admin login successful")
        return True
    else:
        print(f"✗ Admin login failed: {response.text}")
        return False

def get_headers():
    """Get authorization headers"""
    return {"Authorization": f"Bearer {ADMIN_TOKEN}"}

def test_model_status():
    """Test model status endpoint"""
    print("\n=== Testing Model Status ===")
    
    response = requests.get(f"{BASE_URL}/api/ml/risk/status/", headers=get_headers())
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Model status retrieved")
        print(f"  - Trained: {data['model_status']['is_trained']}")
        print(f"  - Features: {data['model_status']['feature_count']}")
        return data
    else:
        print(f"✗ Model status failed: {response.text}")
        return None

def test_individual_risk_prediction():
    """Test individual user risk prediction"""
    print("\n=== Testing Individual Risk Prediction ===")
    
    # Create a test user first
    create_test_user()
    
    # Use your existing employee user ID
    test_data = {
        "userID": "USR-1758056940",  # Your employee userID
        "simulationID": "TEST-SIM-001"
    }
    
    response = requests.post(f"{BASE_URL}/api/ml/risk/predict/", 
                           json=test_data, headers=get_headers())
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Risk prediction successful")
        print(f"  - Risk ID: {data['riskID']}")
        print(f"  - Risk Score: {data['prediction']['risk_score']}")
        print(f"  - Risk Level: {data['prediction']['risk_level']}")
        return data
    else:
        print(f"✗ Risk prediction failed: {response.text}")
        return None

def test_comprehensive_assessment():
    """Test comprehensive risk assessment"""
    print("\n=== Testing Comprehensive Assessment ===")
    
    test_data = {
        "userID": "USR-1758056940",  # Your employee userID
        "include_recommendations": True
    }
    
    response = requests.post(f"{BASE_URL}/api/ml/risk/comprehensive/", 
                           json=test_data, headers=get_headers())
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Comprehensive assessment successful")
        print(f"  - Overall Risk: {data['overall_risk']['level']} ({data['overall_risk']['score']})")
        print(f"  - Confidence: {data['overall_risk']['confidence']}")
        recommendations = data.get('recommendations', [])
        print(f"  - Recommendations: {len(recommendations)}")
        return data
    else:
        print(f"✗ Comprehensive assessment failed: {response.text}")
        return None

def test_simulation_impact():
    """Test simulation impact assessment"""
    print("\n=== Testing Simulation Impact ===")
    
    test_data = {
        "userID": "USR-1758056940",  # Your employee userID
        "simulationID": "SIM-TEST-001",
        "simulation_result": {
            "passed": False,
            "score": 65,
            "time_taken": 120,
            "mistakes": 3
        }
    }
    
    response = requests.post(f"{BASE_URL}/api/ml/risk/simulation-impact/", 
                           json=test_data, headers=get_headers())
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Simulation impact assessment successful")
        print(f"  - Risk Score: {data['simulation_impact']['risk_score']}")
        print(f"  - Risk Level: {data['simulation_impact']['risk_level']}")
        print(f"  - Recommendations: {len(data['simulation_impact']['recommendations'])}")
        return data
    else:
        print(f"✗ Simulation impact failed: {response.text}")
        return None

def test_risk_history():
    """Test risk history retrieval"""
    print("\n=== Testing Risk History ===")
    
    response = requests.get(f"{BASE_URL}/api/ml/risk/history/?userID=USR-1758056940", 
                          headers=get_headers())
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Risk history retrieved")
        print(f"  - Total assessments: {data['total_assessments']}")
        return data
    else:
        print(f"✗ Risk history failed: {response.text}")
        return None

def test_batch_assessment():
    """Test batch risk assessment"""
    print("\n=== Testing Batch Assessment ===")
    
    test_data = {
        "userIDs": ["USR-1758056940"],  # Your employee userID
        "simulationID": "BATCH-TEST-001"
    }
    
    response = requests.post(f"{BASE_URL}/api/ml/risk/batch/", 
                           json=test_data, headers=get_headers())
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Batch assessment successful")
        print(f"  - Processed: {data['processed']}")
        print(f"  - Errors: {data['errors']}")
        return data
    else:
        print(f"✗ Batch assessment failed: {response.text}")
        return None

def train_ml_models():
    """Train the ML risk scoring models"""
    print("\n=== Training ML Models ===")
    
    train_data = {
        "use_existing_data": True
    }
    
    response = requests.post(f"{BASE_URL}/api/ml/risk/train/", 
                           json=train_data, headers=get_headers())
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Model training successful")
        print(f"  - Training samples: {data.get('training_samples', 0)}")
        print(f"  - Message: {data.get('message', 'No message')}")
        return True
    else:
        print(f"✗ Model training failed: {response.text}")
        return False

def create_test_user():
    """Create a test user for testing"""
    test_user_data = {
        "userID": "TEST-USER-001",
        "email": "testuser@example.com",
        "username": "testuser001",
        "password": "TestPass123",
        "role": "EMPLOYEE",
        "department": "IT",
        "firstName": "Test",
        "lastName": "User"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/users/register/", json=test_user_data)
        if response.status_code in [200, 201]:
            print("✓ Test user created successfully")
        elif "already exists" in response.text.lower():
            print("✓ Test user already exists")
        else:
            print(f"⚠ Test user creation response: {response.status_code}")
    except Exception as e:
        print(f"⚠ Test user creation failed: {e}")

def main():
    """Run all tests"""
    print("Starting ML Integration Tests...")
    
    # Login first
    if not login_admin():
        print("Cannot proceed without admin login")
        return
    
    # Train ML models first
    train_ml_models()
    
    # Run tests
    test_model_status()
    test_individual_risk_prediction()
    test_comprehensive_assessment()
    test_simulation_impact()
    test_risk_history()
    test_batch_assessment()
    
    print("\n=== Test Summary ===")
    print("All tests completed. Check output above for results.")

if __name__ == "__main__":
    main()