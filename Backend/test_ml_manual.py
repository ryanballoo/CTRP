"""
Manual ML Testing Script
=======================

Simple script to test ML components without Django server.
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

def test_imports():
    """Test if all ML components can be imported"""
    print("=== Testing Imports ===")
    
    try:
        from ml.models.risk_scoring import risk_scoring_ensemble
        print("✓ Risk scoring ensemble imported")
        
        from ml.data.collectors import MLDataCollector
        print("✓ ML data collector imported")
        
        from ml.survey_risk import survey_risk_scorer
        print("✓ Survey risk scorer imported")
        
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def test_risk_ensemble():
    """Test risk scoring ensemble"""
    print("\n=== Testing Risk Ensemble ===")
    
    try:
        from ml.models.risk_scoring import risk_scoring_ensemble
        
        # Test feature extraction
        mock_user_data = {
            'failed_simulations': 2,
            'total_simulations': 10,
            'avg_response_time': 45,
            'total_sessions': 25,
            'missed_trainings': 1
        }
        
        features = risk_scoring_ensemble.extract_features(mock_user_data)
        print(f"✓ Feature extraction: {features.shape}")
        
        # Test prediction (will use default if not trained)
        prediction = risk_scoring_ensemble.predict_risk(mock_user_data)
        print(f"✓ Risk prediction: {prediction['risk_level']} ({prediction['risk_score']})")
        
        return True
    except Exception as e:
        print(f"✗ Risk ensemble test failed: {e}")
        return False

def test_survey_scorer():
    """Test survey risk scorer"""
    print("\n=== Testing Survey Scorer ===")
    
    try:
        from ml.survey_risk import survey_risk_scorer
        
        # Mock survey data
        survey_data = {
            'organizationName': 'Test Corp',
            'industryType': 'Technology',
            'numEmployees': 150,
            'location': 'Dubai',
            'trainingFrequency': 'Quarterly',
            'dedicatedSecurityTeam': 'Yes',
            'securityTools': ['Antivirus', 'Firewall', 'SIEM'],
            'incidentLast12Months': 'No',
            'mfaUsage': 'Yes'
        }
        
        result = survey_risk_scorer.calculate_risk_score(survey_data)
        print(f"✓ Survey risk assessment: {result['risk_level']} ({result['risk_score']})")
        print(f"  - Recommendations: {len(result['recommendations'])}")
        
        return True
    except Exception as e:
        print(f"✗ Survey scorer test failed: {e}")
        return False

def test_data_collector():
    """Test ML data collector"""
    print("\n=== Testing Data Collector ===")
    
    try:
        from ml.data.collectors import MLDataCollector
        
        collector = MLDataCollector()
        print("✓ Data collector initialized")
        
        # Test mock data collection
        mock_data = collector.collect_user_data("TEST-USER-001")
        print(f"✓ Mock data collected: {len(mock_data)} features")
        
        return True
    except Exception as e:
        print(f"✗ Data collector test failed: {e}")
        return False

def test_integration_service():
    """Test risk integration service"""
    print("\n=== Testing Integration Service ===")
    
    try:
        from ml.services.risk_integration_service import RiskIntegrationService
        
        service = RiskIntegrationService()
        print("✓ Integration service initialized")
        
        # Test with mock context
        mock_context = {
            'method': 'GET',
            'path': '/api/test/',
            'ip_address': '127.0.0.1'
        }
        
        # This will fail gracefully if user doesn't exist
        result = service._assess_behavioral_risk("TEST-USER", mock_context)
        print(f"✓ Behavioral assessment: {result['score']}")
        
        return True
    except Exception as e:
        print(f"✗ Integration service test failed: {e}")
        return False

def main():
    """Run all manual tests"""
    print("Starting Manual ML Tests...\n")
    
    tests = [
        test_imports,
        test_risk_ensemble,
        test_survey_scorer,
        test_data_collector,
        test_integration_service
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n=== Test Results ===")
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✓ All tests passed! ML integration is working.")
    else:
        print("✗ Some tests failed. Check errors above.")

if __name__ == "__main__":
    main()