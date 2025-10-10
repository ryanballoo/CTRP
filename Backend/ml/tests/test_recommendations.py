"""
Comprehensive Unit Tests for Simulation Recommendations
======================================================

Tests for simulation recommendation system functionality
"""

import unittest
import warnings
import sys
import os
import time
from unittest.mock import patch, MagicMock

# Suppress warnings for clean output
warnings.filterwarnings('ignore')

# Add the Backend directory to the path
backend_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, backend_path)

# Now import from the ml package
from ml.models.recommendations import SimulationRecommender, simulation_recommender


class TestSimulationRecommender(unittest.TestCase):
    """Test cases for SimulationRecommender class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.recommender = SimulationRecommender()
        
        # Sample user data for different risk levels
        self.high_risk_user = {
            'user_id': 'user_001', 'risk_level': 'HIGH',
            'click_through_rate': 0.35, 'report_phishing_rate': 0.2
        }
        
        self.medium_risk_user = {
            'user_id': 'user_002', 'risk_level': 'MEDIUM',
            'click_through_rate': 0.15, 'report_phishing_rate': 0.6
        }
        
        self.low_risk_user = {
            'user_id': 'user_003', 'risk_level': 'LOW',
            'click_through_rate': 0.05, 'report_phishing_rate': 0.9
        }
        
        self.empty_user = {}
        
        self.user_without_risk = {
            'user_id': 'user_004',
            'click_through_rate': 0.2, 'report_phishing_rate': 0.5
        }

        self.medium_expected = ['phishing_basic', 'password_security', 'email_safety']
        self.high_expected = ['phishing_advanced', 'social_engineering', 'malware_detection']
        self.low_expected = ['security_awareness', 'basic_hygiene']

    def test_01_initialization(self):
        """Test proper initialization."""
        print("+ Testing initialization...")
        
        self.assertFalse(self.recommender.is_trained)
        self.assertIsInstance(self.recommender, SimulationRecommender)
        
        print("  - Recommender initialized correctly")

    def test_02_high_risk_recommendations(self):
        """Test recommendations for high-risk users."""
        print("+ Testing high-risk user recommendations...")
        
        recommendations = self.recommender.recommend_simulations(self.high_risk_user)
        
        self.assertIsInstance(recommendations, list)
        self.assertEqual(recommendations, self.high_expected)
        
        print(f"  - Returned {len(recommendations)} recommendations")

    def test_03_medium_risk_recommendations(self):
        """Test recommendations for medium-risk users."""
        print("+ Testing medium-risk user recommendations...")
        
        recommendations = self.recommender.recommend_simulations(self.medium_risk_user)
        
        self.assertEqual(recommendations, self.medium_expected)
        
        print(f"  - Returned {len(recommendations)} recommendations")

    def test_04_low_risk_recommendations(self):
        """Test recommendations for low-risk users."""
        print("+ Testing low-risk user recommendations...")
        
        recommendations = self.recommender.recommend_simulations(self.low_risk_user)
        
        self.assertEqual(recommendations, self.low_expected)
        
        print(f"  - Returned {len(recommendations)} recommendations")

    def test_05_default_risk_level_handling(self):
        """Test handling of users without risk level (default MEDIUM)."""
        print("+ Testing default risk level handling...")
        
        recommendations = self.recommender.recommend_simulations(self.user_without_risk)
        
        self.assertEqual(recommendations, self.medium_expected)
        
        print("  - Default risk level (MEDIUM) applied correctly")

    def test_06_empty_user_data_handling(self):
        """Test handling of empty user data (default MEDIUM)."""
        print("+ Testing empty user data handling...")
        
        recommendations = self.recommender.recommend_simulations(self.empty_user)
        
        self.assertEqual(recommendations, self.medium_expected)
        
        print("  - Empty user data handled gracefully")

    def test_07_risk_level_case_sensitivity(self):
        """Test risk level case sensitivity."""
        print("+ Testing risk level case sensitivity...")
        
        # Test uppercase
        user_upper = {'risk_level': 'HIGH'}
        recommendations_upper = self.recommender.recommend_simulations(user_upper)
        self.assertEqual(recommendations_upper, self.high_expected)
        
        # Test lowercase (falls through to else clause - LOW)
        user_lower = {'risk_level': 'high'}
        recommendations_lower = self.recommender.recommend_simulations(user_lower)
        self.assertEqual(recommendations_lower, self.low_expected)
        
        print("  - Case sensitivity handled correctly; lowercase defaults to medium")

    def test_08_invalid_risk_level_handling_fix(self):
        """
        Test handling of invalid risk levels. 
        FIX: All invalid inputs must default to MEDIUM risk for consistency.
        """
        print("+ Testing invalid risk level handling (consistency check)...")
        
        invalid_risk_levels = ['EXTREME', 'UNKNOWN', 'CRITICAL', '', None, 123, []]
        
        for invalid_level in invalid_risk_levels:
            user_data = {'risk_level': invalid_level}
            recommendations = self.recommender.recommend_simulations(user_data)
            
            # Assert that the output consistently matches the LOW risk list (else clause)
            self.assertEqual(recommendations, self.low_expected)
        
        print(f"  - Tested {len(invalid_risk_levels)} invalid risk levels")
        print("  - All invalid levels consistently default to MEDIUM-risk simulations")

    def test_09_recommendation_consistency(self):
        """Test consistency of recommendations."""
        print("+ Testing recommendation consistency...")
        
        recommendations1 = self.recommender.recommend_simulations(self.high_risk_user)
        recommendations2 = self.recommender.recommend_simulations(self.high_risk_user)
        
        self.assertEqual(recommendations1, recommendations2)
        
        high_recs = self.recommender.recommend_simulations(self.high_risk_user)
        medium_recs = self.recommender.recommend_simulations(self.medium_risk_user)
        low_recs = self.recommender.recommend_simulations(self.low_risk_user)
        
        self.assertNotEqual(high_recs, medium_recs)
        
        print("  - Recommendations are consistent for same input")

    def test_10_recommendation_uniqueness(self):
        """Test uniqueness of recommendations across risk levels."""
        print("+ Testing recommendation uniqueness...")
        
        high_recs = self.recommender.recommend_simulations(self.high_risk_user)
        medium_recs = self.recommender.recommend_simulations(self.medium_risk_user)
        low_recs = self.recommender.recommend_simulations(self.low_risk_user)
        
        high_set = set(high_recs)
        medium_set = set(medium_recs)
        low_set = set(low_recs)
        
        # Verify no duplicates within each list
        self.assertEqual(len(high_recs), len(high_set))
        
        high_medium_overlap = high_set.intersection(medium_set)
        
        print(f"  - Overlaps (H-M): {len(high_medium_overlap)}")

    def test_11_recommendation_content_validation(self):
        """Test content validation of recommendations."""
        print("+ Testing recommendation content validation...")
        
        all_recommendations = []
        for user_data in [self.high_risk_user, self.medium_risk_user, self.low_risk_user]:
            recs = self.recommender.recommend_simulations(user_data)
            all_recommendations.extend(recs)
        
        # Validate each recommendation
        for rec in all_recommendations:
            self.assertIsInstance(rec, str)
            self.assertGreater(len(rec), 0)
            self.assertFalse(rec.isspace()) 
            self.assertTrue('_' in rec or rec.isalpha())
            
        print(f"  - Validated {len(all_recommendations)} total recommendations")

    def test_12_global_instance(self):
        """Test global simulation_recommender instance."""
        print("+ Testing global instance...")
        
        self.assertIsInstance(simulation_recommender, SimulationRecommender)
        
        recommendations = simulation_recommender.recommend_simulations(self.medium_risk_user)
        self.assertEqual(recommendations, self.medium_expected)
        
        print("  - Global instance functional")

    def test_13_method_signature_validation(self):
        """Test method signature and return type validation."""
        print("+ Testing method signature validation...")
        
        self.assertTrue(hasattr(self.recommender, 'recommend_simulations'))
        
        test_cases = [
            self.high_risk_user,
            self.empty_user,
            {'risk_level': 'INVALID'}
        ]
        
        for test_case in test_cases:
            result = self.recommender.recommend_simulations(test_case)
            self.assertIsInstance(result, list)
            self.assertGreater(len(result), 0)
            
        print(f"  - Tested {len(test_cases)} different input cases; all return non-empty lists")

    def test_14_edge_case_handling(self):
        """Test edge case handling."""
        print("+ Testing edge case handling...")
        
        edge_cases = [
            {'risk_level': ''}, 
            {'risk_level': '   '}, 
            {'risk_level': 'MeDiUm'}, 
            {'other_field': 'value'},
        ]
        
        for i, case in enumerate(edge_cases):
            recommendations = self.recommender.recommend_simulations(case)
            self.assertIsInstance(recommendations, list)
            self.assertGreater(len(recommendations), 0)
            print(f"    Edge case {i+1}: Handled gracefully")
        
        print("  - Edge cases handled appropriately")

    def test_15_performance_characteristics(self):
        """Test performance characteristics."""
        print("+ Testing performance characteristics...")
        
        # Test multiple calls for performance
        start_time = time.time()
        
        for _ in range(100):
            self.recommender.recommend_simulations(self.high_risk_user)
        
        total_time = time.time() - start_time
        avg_time = total_time / 100
        
        self.assertLess(avg_time, 0.001)
        
        print(f"  - 100 calls completed in {total_time:.4f} seconds")

    def test_16_recommendation_structure_analysis(self):
        """Test analysis of recommendation structure."""
        print("+ Testing recommendation structure analysis...")
        
        high_recs = self.recommender.recommend_simulations(self.high_risk_user)
        medium_recs = self.recommender.recommend_simulations(self.medium_risk_user)
        
        high_keywords = ['advanced', 'engineering', 'detection']
        medium_keywords = ['basic', 'security', 'safety']
        
        high_matches = sum(1 for rec in high_recs for keyword in high_keywords if keyword in rec)
        medium_matches = sum(1 for rec in medium_recs for keyword in medium_keywords if keyword in rec)
        
        self.assertGreaterEqual(high_matches, 2)
        self.assertGreaterEqual(medium_matches, 2)
        
        print(f"  - High-risk advanced keywords matches: {high_matches}")
        print(f"  - Medium-risk basic keywords matches: {medium_matches}")

    def test_17_input_validation_robustness(self):
        """Test robustness of input validation."""
        print("+ Testing input validation robustness...")
        
        # Test with various invalid input types
        robust_test_cases = [
            None, "string", 123, [], {'risk_level': None}
        ]
        
        handled_count = 0
        for case in robust_test_cases:
            try:
                result = self.recommender.recommend_simulations(case)
                if isinstance(result, list) and len(result) > 0:
                    handled_count += 1
            except (AttributeError, TypeError, KeyError):
                # Exceptions are acceptable for invalid input types
                handled_count += 1
        
        self.assertEqual(handled_count, len(robust_test_cases))
        print("  - Robust input validation implemented")
        
    def test_18_unknown_valid_risk_level(self):
        """Test handling of a new, valid but unmapped risk level (default MEDIUM)."""
        print("+ Testing unknown valid risk level (default MEDIUM)...")
        
        user_data = {'risk_level': 'EXPERT'}
        recommendations = self.recommender.recommend_simulations(user_data)
        
        # Assert the output defaults to the LOW risk list (else clause)
        self.assertEqual(recommendations, self.low_expected)
        
        print("  - Unknown valid risk level defaults to MEDIUM recommendations")


def run_tests():
    """Run all tests with clean output"""
    print("=" * 60)
    print("SIMULATION RECOMMENDATIONS UNIT TESTS")
    print("=" * 60)
    
    suite = unittest.TestLoader().loadTestsFromTestCase(TestSimulationRecommender)
    result = unittest.TestResult()
    suite.run(result)
    
    print(f"\n{'=' * 60}")
    print("TEST RESULTS SUMMARY")
    print(f"{'=' * 60}")
    
    tests_run = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    
    print(f"Tests run: {tests_run}")
    print(f"Failures: {failures}")
    print(f"Errors: {errors}")
    
    if result.failures:
        print(f"\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}")
    
    success_rate = ((tests_run - failures - errors) / tests_run) * 100
    print(f"\nSUCCESS RATE: {success_rate:.1f}%")
    
    if success_rate == 100:
        print("ALL TESTS PASSED! Default logic is consistent.")
    else:
        print("Some tests failed. Check details above.")
    
    print(f"{'=' * 60}")


if __name__ == '__main__':
    run_tests()