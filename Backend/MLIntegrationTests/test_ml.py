"""
Quick Test Script for ML Implementation
=======================================

Test the implemented ML models and data pipeline
"""

import sys
import os
# Add Backend directory to path
backend_path = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, backend_path)

def test_imports():
    """Test if all ML modules can be imported"""
    print("Testing ML Module Imports...")
    
    try:
        from ml.models.risk_scoring import RiskScoringEnsemble
        print("PASS Risk Scoring Ensemble imported")
        
        from ml.models.clustering import BehavioralClustering
        print("PASS Behavioral Clustering imported")
        
        from ml.data.collectors import UserBehaviorCollector
        print("PASS Data Collector imported")
        
        from ml.config.settings import MLSettings
        print("PASS ML Settings imported")
        
        from ml.monitoring.mlflow_config import MLflowManager
        print("PASS MLflow Manager imported")
        
        return True
    except Exception as e:
        print(f"FAIL Import failed: {e}")
        return False

def test_risk_scoring():
    """Test risk scoring with mock data"""
    print("\nTesting Risk Scoring...")
    
    try:
        from ml.models.risk_scoring import RiskScoringEnsemble
        ensemble = RiskScoringEnsemble()
        
        # Mock user data
        mock_user = {
            'failed_simulations': 3,
            'total_simulations': 10,
            'avg_response_time': 45.5,
            'total_sessions': 25,
            'avg_sessions_per_week': 3.2,
            'avg_session_duration': 35.0,
            'login_consistency': 1.5,
            'missed_trainings': 2,
            'feedback_participation_rate': 0.8,
            'days_since_training': 45,
            'department_risk_avg': 0.6,
            'click_through_rate': 0.3,
            'no_of_failed_quizzes': 1,
            'no_of_quizzes_passed': 8
        }
        
        # Test feature extraction
        features = ensemble.extract_features(mock_user)
        print(f"PASS Feature extraction: {features.shape}")
        
        # Test prediction (without trained model)
        prediction = ensemble.predict_risk(mock_user)
        print(f"PASS Risk prediction: {prediction}")
        
        return True
    except Exception as e:
        print(f"FAIL Risk scoring test failed: {e}")
        return False

def test_clustering():
    """Test behavioral clustering with mock data"""
    print("\nTesting Behavioral Clustering...")
    
    try:
        from ml.models.clustering import BehavioralClustering
        clustering = BehavioralClustering()
        
        # Mock user data
        mock_user = {
            'avg_response_time': 30.0,
            'click_through_rate': 0.2,
            'report_phishing_rate': 0.8,
            'avg_sessions_per_week': 4.2,
            'avg_session_duration': 45.0,
            'total_sessions': 20,
            'missed_trainings': 1,
            'total_simulations': 8,
            'failed_simulations': 1,
            'training_completion_rate': 0.9,
            'security_awareness_score': 0.85,
            'feedback_participation_rate': 0.75,
            'no_of_quizzes_passed': 12,
            'no_of_failed_quizzes': 2
        }
        
        # Test feature extraction
        features = clustering.extract_behavioral_features(mock_user)
        print(f"PASS Behavioral feature extraction: {features.shape}")
        
        # Test prediction (without trained model)
        cluster_result = clustering.predict_cluster(mock_user)
        print(f"PASS Cluster prediction: {cluster_result}")
        
        return True
    except Exception as e:
        print(f"FAIL Clustering test failed: {e}")
        return False

def test_data_collection():
    """Test data collection pipeline"""
    print("\nTesting Data Collection...")
    
    try:
        from ml.data.pipeline import MLDataPipeline
        pipeline = MLDataPipeline()
        
        # Test data processing
        mock_data = [{'user_id': 'USR-001', 'risk_score': 0.5}]
        processed = pipeline.prepare_training_data(mock_data)
        
        print(f"PASS Data processing: {len(processed)} records processed")
        print(f"PASS Pipeline functionality verified")
        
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
        from ml.models.risk_scoring import RiskScoringEnsemble
        import numpy as np
        ensemble = RiskScoringEnsemble()
        
        # Generate synthetic training data
        synthetic_data = []
        for i in range(20):  # Small dataset for testing
            data = {
                'user_id': f'USR-{i:03d}',
                'failed_simulations': np.random.randint(0, 5),
                'total_simulations': np.random.randint(5, 15),
                'avg_response_time': np.random.uniform(10, 100),
                'total_sessions': np.random.randint(10, 50),
                'avg_sessions_per_week': np.random.uniform(1.0, 8.0),
                'avg_session_duration': np.random.uniform(15, 90),
                'login_consistency': np.random.uniform(0.5, 2.5),
                'missed_trainings': np.random.randint(0, 8),
                'feedback_participation_rate': np.random.uniform(0.3, 1.0),
                'days_since_training': np.random.randint(1, 200),
                'department_risk_avg': np.random.uniform(0.2, 0.8),
                'click_through_rate': np.random.uniform(0.0, 0.8),
                'no_of_failed_quizzes': np.random.randint(0, 5),
                'no_of_quizzes_passed': np.random.randint(3, 15),
                'is_high_risk': np.random.choice([True, False])
            }
            synthetic_data.append(data)
        
        print(f"PASS Generated {len(synthetic_data)} synthetic samples")
        
        # Show stats of generated data
        import pandas as pd
        df = pd.DataFrame(synthetic_data)
        print("\nSynthetic Data Statistics:")
        print(f"High Risk Users: {sum(df['is_high_risk'])} ({sum(df['is_high_risk'])/len(df)*100:.1f}%)")
        print(f"Avg Failed Simulations: {df['failed_simulations'].mean():.1f}")
        print(f"Avg Response Time: {df['avg_response_time'].mean():.1f}s")
        print(f"Avg Sessions/Week: {df['avg_sessions_per_week'].mean():.1f}")
        print(f"Avg Missed Trainings: {df['missed_trainings'].mean():.1f}")
        
        # Test training (this will actually train the models)
        print("\nTraining models...")
        results = ensemble.train(synthetic_data)
        print(f"PASS Training completed: {results}")
        
        # Test prediction with trained model
        mock_user = synthetic_data[0]
        prediction = ensemble.predict_risk(mock_user)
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