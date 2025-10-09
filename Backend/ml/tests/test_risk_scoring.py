"""
Unit Tests for Risk Scoring Models
==================================
Comprehensive test suite for risk scoring ensemble
"""

import unittest
import numpy as np
import sys
import os
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')
os.environ['PYTHONWARNINGS'] = 'ignore'

# Add Backend to path
backend_path = os.path.join(os.path.dirname(__file__), '..', '..')
sys.path.insert(0, backend_path)

from ml.models.risk_scoring import RiskScoringEnsemble

class CustomTestResult(unittest.TextTestResult):
    def startTest(self, test):
        test_name = test._testMethodName.replace('test_', '').replace('_', ' ').title()
        print(f"\n🗂️ {test_name}")
        print(f"   Testing: {test._testMethodDoc or 'No description'}")
        super().startTest(test)
    
    def addSuccess(self, test):
        print(f"   ✅ PASSED")
        super().addSuccess(test)
    
    def addFailure(self, test, err):
        print(f"   ❌ FAILED: {str(err[1]).split('AssertionError:')[-1].strip()}")
        super().addFailure(test, err)
    
    def addError(self, test, err):
        print(f"   ⚠️ ERROR: {str(err[1]).split('Error:')[-1].strip()}")
        super().addError(test, err)

class TestRiskScoringEnsemble(unittest.TestCase):
    """Test cases for RiskScoringEnsemble"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.ensemble = RiskScoringEnsemble()
        self.sample_user_data = {
            'failed_simulations': 5,
            'total_simulations': 10,
            'avg_response_time': 30,
            'total_sessions': 20,
            'avg_sessions_per_week': 3.0,
            'avg_session_duration': 25,
            'login_consistency': 0.8,
            'missed_trainings': 1,
            'feedback_participation_rate': 0.7,
            'days_since_training': 15,
            'department_risk_avg': 0.3,
            'click_through_rate': 0.6,
            'no_of_failed_quizzes': 2,
            'no_of_quizzes_passed': 8
        }
        
    def test_feature_extraction(self):
        """Validates that 15 features are correctly extracted from user data"""
        features = self.ensemble.extract_features(self.sample_user_data)
        print(f"     → Extracted {features.shape[1]} features from user data")
        
        # Check shape
        self.assertEqual(features.shape, (1, 15))
        
        # Check specific values
        self.assertEqual(features[0][0], 5)  # failed_simulations
        self.assertEqual(features[0][1], 10)  # total_simulations
        self.assertEqual(features[0][2], 0.5)  # success_rate (5/10)
        print(f"     → Success rate calculated: {features[0][2]} (5 failed / 10 total)")
        
    def test_success_rate_calculation(self):
        """Verifies success rate calculation logic and edge cases"""
        # Normal case
        rate = self.ensemble._calculate_success_rate({
            'total_simulations': 10,
            'failed_simulations': 3
        })
        print(f"     → Normal case: 7/10 success = {rate}")
        self.assertEqual(rate, 0.7)
        
        # Edge case: no simulations
        rate = self.ensemble._calculate_success_rate({
            'total_simulations': 0,
            'failed_simulations': 0
        })
        print(f"     → Edge case: 0/0 simulations = {rate} (default)")
        self.assertEqual(rate, 0.5)
        
    def test_predict_risk_untrained(self):
        """Ensures untrained model returns safe default predictions"""
        result = self.ensemble.predict_risk(self.sample_user_data)
        print(f"     → Untrained model defaults: {result['risk_level']} ({result['risk_score']})")
        
        self.assertEqual(result['risk_score'], 0.5)
        self.assertEqual(result['risk_level'], 'MEDIUM')
        self.assertEqual(result['confidence'], 0.0)
        
    def test_training_with_sample_data(self):
        """Trains ensemble of 3 models and validates training metrics"""
        training_data = self._create_training_data()
        print(f"     → Training with {len(training_data)} samples")
        
        results = self.ensemble.train(training_data)
        print(f"     → Training completed successfully")
        
        # Check training completed
        self.assertTrue(self.ensemble.is_trained)
        
        # Check results structure
        self.assertIn('logistic', results)
        self.assertIn('xgboost', results)
        self.assertIn('lightgbm', results)
        
        # Check metrics exist
        for model_name in results:
            self.assertIn('cv_auc_mean', results[model_name])
            self.assertIn('cv_auc_std', results[model_name])
            auc = results[model_name]['cv_auc_mean']
            print(f"     → {model_name.capitalize()}: AUC = {auc:.3f}")
            
    def test_risk_prediction_after_training(self):
        """Validates risk predictions correctly classify high vs low risk users"""
        training_data = self._create_training_data()
        self.ensemble.train(training_data)
        
        # Test high-risk user
        high_risk_user = {
            'failed_simulations': 15,
            'total_simulations': 20,
            'avg_response_time': 80,
            'total_sessions': 5,
            'avg_sessions_per_week': 0.5,
            'avg_session_duration': 5,
            'login_consistency': 0.1,
            'missed_trainings': 8,
            'feedback_participation_rate': 0.0,
            'days_since_training': 200,
            'department_risk_avg': 0.9,
            'click_through_rate': 0.0,
            'no_of_failed_quizzes': 10,
            'no_of_quizzes_passed': 0
        }
        
        result = self.ensemble.predict_risk(high_risk_user)
        
        # Should be high risk
        self.assertGreater(result['risk_score'], 0.7)
        self.assertEqual(result['risk_level'], 'HIGH')
        
        # Test low-risk user
        low_risk_user = {
            'failed_simulations': 0,
            'total_simulations': 20,
            'avg_response_time': 10,
            'total_sessions': 50,
            'avg_sessions_per_week': 6.0,
            'avg_session_duration': 40,
            'login_consistency': 0.95,
            'missed_trainings': 0,
            'feedback_participation_rate': 0.9,
            'days_since_training': 5,
            'department_risk_avg': 0.1,
            'click_through_rate': 0.9,
            'no_of_failed_quizzes': 0,
            'no_of_quizzes_passed': 15
        }
        
        result = self.ensemble.predict_risk(low_risk_user)
        
        # Should be low risk
        self.assertLess(result['risk_score'], 0.4)
        self.assertEqual(result['risk_level'], 'LOW')
        
        high_score = self.ensemble.predict_risk(high_risk_user)['risk_score']
        print(f"     → High risk user: {high_score:.3f} (HIGH)")
        print(f"     → Low risk user: {result['risk_score']:.3f} (LOW)")
        
    def test_model_weights(self):
        """Verifies ensemble weights are properly configured and sum to 1.0"""
        weights = self.ensemble.weights
        print(f"     → Ensemble weights: {weights}")
        
        # Check all models have weights
        self.assertIn('logistic', weights)
        self.assertIn('xgboost', weights)
        self.assertIn('lightgbm', weights)
        
        # Check weights sum to 1
        total_weight = sum(weights.values())
        print(f"     → Total weight sum: {total_weight}")
        self.assertAlmostEqual(total_weight, 1.0, places=2)
        
    def test_missing_data_handling(self):
        """Tests graceful handling of incomplete user data with defaults"""
        incomplete_data = {
            'failed_simulations': 3,
            'total_simulations': 10
            # Missing other fields
        }
        print(f"     → Testing with only 2/15 fields provided")
        
        features = self.ensemble.extract_features(incomplete_data)
        
        # Should still extract 15 features with defaults
        self.assertEqual(features.shape, (1, 15))
        print(f"     → Successfully extracted {features.shape[1]} features with defaults")
        
        # Check default values are used
        self.assertEqual(features[0][0], 3)  # failed_simulations
        self.assertEqual(features[0][1], 10)  # total_simulations
        self.assertEqual(features[0][3], 0)   # avg_response_time (default)
        print(f"     → Default values applied correctly")
        
    def _create_training_data(self):
        """Create sample training data for testing"""
        np.random.seed(42)
        training_data = []
        
        # High-risk samples
        for i in range(30):
            training_data.append({
                'failed_simulations': np.random.randint(8, 15),
                'total_simulations': np.random.randint(10, 20),
                'avg_response_time': np.random.uniform(50, 90),
                'total_sessions': np.random.randint(3, 10),
                'avg_sessions_per_week': np.random.uniform(0.5, 2.0),
                'avg_session_duration': np.random.uniform(5, 15),
                'login_consistency': np.random.uniform(0.1, 0.4),
                'missed_trainings': np.random.randint(4, 10),
                'feedback_participation_rate': np.random.uniform(0.0, 0.3),
                'days_since_training': np.random.randint(60, 200),
                'department_risk_avg': np.random.uniform(0.6, 0.9),
                'click_through_rate': np.random.uniform(0.0, 0.3),
                'no_of_failed_quizzes': np.random.randint(5, 12),
                'no_of_quizzes_passed': np.random.randint(0, 3),
                'is_high_risk': 1
            })
        
        # Low-risk samples
        for i in range(30):
            training_data.append({
                'failed_simulations': np.random.randint(0, 3),
                'total_simulations': np.random.randint(15, 25),
                'avg_response_time': np.random.uniform(10, 30),
                'total_sessions': np.random.randint(20, 40),
                'avg_sessions_per_week': np.random.uniform(3.0, 6.0),
                'avg_session_duration': np.random.uniform(20, 40),
                'login_consistency': np.random.uniform(0.7, 1.0),
                'missed_trainings': np.random.randint(0, 2),
                'feedback_participation_rate': np.random.uniform(0.6, 1.0),
                'days_since_training': np.random.randint(1, 30),
                'department_risk_avg': np.random.uniform(0.1, 0.4),
                'click_through_rate': np.random.uniform(0.6, 1.0),
                'no_of_failed_quizzes': np.random.randint(0, 2),
                'no_of_quizzes_passed': np.random.randint(8, 15),
                'is_high_risk': 0
            })
        
        return training_data

if __name__ == '__main__':
    print("🧪 ML Risk Scoring Test Suite")
    print("=" * 50)
    
    suite = unittest.TestLoader().loadTestsFromTestCase(TestRiskScoringEnsemble)
    runner = unittest.TextTestRunner(
        resultclass=CustomTestResult,
        verbosity=0,
        stream=sys.stdout,
        buffer=True
    )
    
    result = runner.run(suite)
    
    print("\n" + "=" * 50)
    print(f"📊 Final Results:")
    print(f"   ✅ Passed: {result.testsRun - len(result.failures) - len(result.errors)}/{result.testsRun}")
    print(f"   ❌ Failed: {len(result.failures)}")
    print(f"   ⚠️ Errors: {len(result.errors)}")
    print(f"   🎯 Success Rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")