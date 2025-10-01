"""
Quick Test Script for ML Implementation
=======================================

Test the implemented ML models and data pipeline
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'ml'))

def test_imports():
    """Test if all ML modules can be imported"""
    print("Testing ML Module Imports...")
    
    try:
        from ml.models.risk_scoring import risk_scoring_ensemble
        print("PASS Risk Scoring Ensemble imported")
        
        from ml.models.clustering import behavioral_clustering
        print("PASS Behavioral Clustering imported")
        
        from ml.data.collectors import UserBehaviorCollector
        print("PASS Data Collector imported")
        
        from ml.config.settings import MLSettings
        print("PASS ML Settings imported")
        
        from ml.monitoring.mlflow_config import mlflow_manager
        print("PASS MLflow Manager imported")
        
        return True
    except Exception as e:
        print(f"FAIL Import failed: {e}")
        return False

def test_risk_scoring():
    """Test risk scoring with mock data"""
    print("\nTesting Risk Scoring...")
    
    try:
        from ml.models.risk_scoring import risk_scoring_ensemble
        
        # Mock user data
        mock_user = {
            'failed_simulations': 3,
            'total_simulations': 10,
            'avg_response_time': 45.5,
            'login_frequency': 2.1,
            'off_hours_access': 2,
            'suspicious_endpoints': 1,
            'rapid_requests': 5,
            'days_since_training': 45,
            'department_risk_avg': 0.6,
            'click_through_rate': 0.3
        }
        
        # Test feature extraction
        features = risk_scoring_ensemble.extract_features(mock_user)
        print(f"PASS Feature extraction: {features.shape}")
        
        # Test prediction (without trained model)
        prediction = risk_scoring_ensemble.predict_risk(mock_user)
        print(f"PASS Risk prediction: {prediction}")
        
        return True
    except Exception as e:
        print(f"FAIL Risk scoring test failed: {e}")
        return False

def test_clustering():
    """Test behavioral clustering with mock data"""
    print("\nTesting Behavioral Clustering...")
    
    try:
        from ml.models.clustering import behavioral_clustering
        
        # Mock user data
        mock_user = {
            'avg_response_time': 30.0,
            'click_through_rate': 0.2,
            'report_phishing_rate': 0.8,
            'login_frequency': 1.5,
            'off_hours_access': 1,
            'total_access': 50,
            'total_simulations': 8,
            'failed_simulations': 1
        }
        
        # Test feature extraction
        features = behavioral_clustering.extract_behavioral_features(mock_user)
        print(f"PASS Behavioral feature extraction: {features.shape}")
        
        # Test prediction (without trained model)
        cluster_result = behavioral_clustering.predict_cluster(mock_user)
        print(f"PASS Cluster prediction: {cluster_result}")
        
        return True
    except Exception as e:
        print(f"FAIL Clustering test failed: {e}")
        return False

def test_data_collection():
    """Test data collection pipeline"""
    print("\nTesting Data Collection...")
    
    try:
        from ml.data.collectors import UserBehaviorCollector
        collector = UserBehaviorCollector()
        
        # Test feature collection for mock user
        mock_user_id = "USR-TEST-001"
        features = collector.extract_features(mock_user_id, days_back=7)
        
        if features:
            print(f"PASS Feature collection: {len(features)} features collected")
        else:
            print("WARN Feature collection returned None (expected with mock data)")
        
        # Test batch collection
        batch_features = collector.collect_batch_features(["USR-001", "USR-002", "USR-003"])
        print(f"PASS Batch collection: {len(batch_features)} users processed")
        
        return True
    except Exception as e:
        print(f"FAIL Data collection test failed: {e}")
        return False

def test_ml_settings():
    """Test ML configuration"""
    print("\nTesting ML Settings...")
    
    try:
        from ml.config.settings import MLSettings
        
        print(f"PASS Model artifacts path: {MLSettings.MODEL_ARTIFACTS_PATH}")
        print(f"PASS Risk thresholds: {MLSettings.RISK_THRESHOLDS}")
        print(f"PASS Cross-validation folds: {MLSettings.CROSS_VALIDATION_FOLDS}")
        
        # Test model config
        risk_config = MLSettings.get_model_config('risk_scoring')
        print(f"PASS Risk scoring config: {risk_config}")
        
        return True
    except Exception as e:
        print(f"FAIL ML settings test failed: {e}")
        return False

def test_model_training():
    """Test model training with synthetic data"""
    print("\nTesting Model Training...")
    
    try:
        from ml.models.risk_scoring import risk_scoring_ensemble
        import numpy as np
        
        # Generate synthetic training data
        synthetic_data = []
        for i in range(20):  # Small dataset for testing
            data = {
                'user_id': f'USR-{i:03d}',
                'failed_simulations': np.random.randint(0, 5),
                'total_simulations': np.random.randint(5, 15),
                'avg_response_time': np.random.uniform(10, 100),
                'login_frequency': np.random.uniform(0.5, 3.0),
                'off_hours_access': np.random.randint(0, 10),
                'suspicious_endpoints': np.random.randint(0, 3),
                'rapid_requests': np.random.randint(0, 20),
                'days_since_training': np.random.randint(1, 200),
                'department_risk_avg': np.random.uniform(0.2, 0.8),
                'click_through_rate': np.random.uniform(0, 1),
                'is_high_risk': np.random.choice([True, False])
            }
            synthetic_data.append(data)
        
        print(f"PASS Generated {len(synthetic_data)} synthetic samples")
        
        # Test training (this will actually train the models)
        print("Training models...")
        results = risk_scoring_ensemble.train(synthetic_data)
        print(f"PASS Training completed: {results}")
        
        # Test prediction with trained model
        mock_user = synthetic_data[0]
        prediction = risk_scoring_ensemble.predict_risk(mock_user)
        print(f"PASS Trained model prediction: {prediction}")
        
        return True
    except Exception as e:
        print(f"FAIL Model training test failed: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("Starting CyberNest ML Tests\n")
    
    tests = [
        ("Module Imports", test_imports),
        ("Risk Scoring", test_risk_scoring),
        ("Behavioral Clustering", test_clustering),
        ("Data Collection", test_data_collection),
        ("ML Settings", test_ml_settings),
        ("Model Training", test_model_training)
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"FAIL {test_name} crashed: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "PASS" if passed_test else "FAIL"
        print(f"{status} {test_name}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("All tests passed! ML system is working correctly.")
    else:
        print("Some tests failed. Check the output above for details.")

if __name__ == "__main__":
    run_all_tests()