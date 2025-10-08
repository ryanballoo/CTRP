"""
Unit Tests for Survey Risk Scoring

Tests SurveyRiskScorer risk assessment logic.
"""

import pytest
from unittest.mock import patch
from django.test import TestCase
from ml.survey_risk import SurveyRiskScorer, RiskLevel


class TestSurveyRiskScorer(TestCase):
    """Test SurveyRiskScorer risk assessment functionality"""
    
    def setUp(self):
        """Set up test instance and base survey data"""
        self.scorer = SurveyRiskScorer()
        self.base_survey_data = {
            'organizationName': 'Test Corp',
            'industryType': 'Technology',
            'numEmployees': 100,
            'location': 'New York',
            'trainingFrequency': 'quarterly',
            'dedicatedSecurityTeam': 'Yes',
            'securityTools': ['antivirus', 'firewall', 'backup'],
            'incidentLast12Months': 'No',
            'mfaUsage': 'Yes'
        }
    
    def test_high_risk_industry_increases_score(self):
        """Test that high-risk industries like Finance increase risk score"""
        # Test high-risk industry
        high_risk_data = self.base_survey_data.copy()
        high_risk_data['industryType'] = 'Finance'  # High-risk industry
        
        # Test medium-risk industry for comparison
        medium_risk_data = self.base_survey_data.copy()
        medium_risk_data['industryType'] = 'Technology'  # Medium-risk industry
        
        high_result = self.scorer.calculate_risk_score(high_risk_data)
        medium_result = self.scorer.calculate_risk_score(medium_risk_data)
        
        # High-risk industry should have higher score
        self.assertGreater(high_result['risk_score'], medium_result['risk_score'])
        
        # Should contain industry-related risk factor
        self.assertTrue(
            any('risk industry' in factor.lower() for factor in high_result['risk_factors'])
        )
    
    def test_no_security_team_increases_risk(self):
        """Test that having no security team increases risk and adds recommendations"""
        no_team_data = self.base_survey_data.copy()
        no_team_data['dedicatedSecurityTeam'] = 'No'
        
        with_team_data = self.base_survey_data.copy()
        with_team_data['dedicatedSecurityTeam'] = 'Yes'
        
        no_team_result = self.scorer.calculate_risk_score(no_team_data)
        with_team_result = self.scorer.calculate_risk_score(with_team_data)
        
        # No security team should increase risk score
        self.assertGreater(no_team_result['risk_score'], with_team_result['risk_score'])
        
        # Should include security team recommendation
        self.assertTrue(
            any('security team' in rec.lower() for rec in no_team_result['recommendations'])
        )
        
        # Should include risk factor about no security team
        self.assertTrue(
            any('no dedicated security team' in factor.lower() for factor in no_team_result['risk_factors'])
        )
    
    def test_mfa_enabled_decreases_risk(self):
        """Test that MFA usage decreases risk score"""
        no_mfa_data = self.base_survey_data.copy()
        no_mfa_data['mfaUsage'] = 'No'
        
        with_mfa_data = self.base_survey_data.copy()
        with_mfa_data['mfaUsage'] = 'Yes'
        
        no_mfa_result = self.scorer.calculate_risk_score(no_mfa_data)
        with_mfa_result = self.scorer.calculate_risk_score(with_mfa_data)
        
        # No MFA should result in higher risk score
        self.assertGreater(no_mfa_result['risk_score'], with_mfa_result['risk_score'])
        
        # Should include MFA recommendation when not enabled
        self.assertTrue(
            any('mfa' in rec.lower() or 'multi-factor' in rec.lower() 
                for rec in no_mfa_result['recommendations'])
        )
        
        # Should include risk factor about no MFA
        self.assertTrue(
            any('multi-factor authentication' in factor.lower() 
                for factor in no_mfa_result['risk_factors'])
        )
    
    def test_incidents_vs_no_incidents_affects_score(self):
        """Test that recent incidents significantly increase risk score"""
        with_incidents_data = self.base_survey_data.copy()
        with_incidents_data['incidentLast12Months'] = 'Yes'
        
        no_incidents_data = self.base_survey_data.copy()
        no_incidents_data['incidentLast12Months'] = 'No'
        
        with_incidents_result = self.scorer.calculate_risk_score(with_incidents_data)
        no_incidents_result = self.scorer.calculate_risk_score(no_incidents_data)
        
        # Recent incidents should significantly increase risk score
        self.assertGreater(with_incidents_result['risk_score'], no_incidents_result['risk_score'])
        
        # Should include incident-related risk factor
        self.assertTrue(
            any('incident' in factor.lower() for factor in with_incidents_result['risk_factors'])
        )
    
    def test_security_tools_coverage_affects_score(self):
        """Test that comprehensive security tools reduce risk score"""
        # Minimal tools
        minimal_tools_data = self.base_survey_data.copy()
        minimal_tools_data['securityTools'] = ['antivirus']
        
        # Comprehensive tools
        comprehensive_tools_data = self.base_survey_data.copy()
        comprehensive_tools_data['securityTools'] = [
            'antivirus', 'firewall', 'backup', 'siem', 'email security', 'access control'
        ]
        
        # No tools
        no_tools_data = self.base_survey_data.copy()
        no_tools_data['securityTools'] = []
        
        minimal_result = self.scorer.calculate_risk_score(minimal_tools_data)
        comprehensive_result = self.scorer.calculate_risk_score(comprehensive_tools_data)
        no_tools_result = self.scorer.calculate_risk_score(no_tools_data)
        
        # More comprehensive tools should result in lower risk
        self.assertLess(comprehensive_result['risk_score'], minimal_result['risk_score'])
        self.assertLess(minimal_result['risk_score'], no_tools_result['risk_score'])
        
        # No tools should generate recommendations
        self.assertTrue(
            any('security tool' in rec.lower() for rec in no_tools_result['recommendations'])
        )
    
    def test_training_frequency_affects_score(self):
        """Test that training frequency affects risk score appropriately"""
        # No training
        no_training_data = self.base_survey_data.copy()
        no_training_data['trainingFrequency'] = 'never'
        
        # Regular training
        regular_training_data = self.base_survey_data.copy()
        regular_training_data['trainingFrequency'] = 'monthly'
        
        no_training_result = self.scorer.calculate_risk_score(no_training_data)
        regular_training_result = self.scorer.calculate_risk_score(regular_training_data)
        
        # No training should result in higher risk
        self.assertGreater(no_training_result['risk_score'], regular_training_result['risk_score'])
        
        # Should include training recommendation when no training
        self.assertTrue(
            any('training' in rec.lower() for rec in no_training_result['recommendations'])
        )
    
    def test_company_size_affects_score(self):
        """Test that company size affects risk score (larger = more complex)"""
        # Small company
        small_company_data = self.base_survey_data.copy()
        small_company_data['numEmployees'] = 10
        
        # Large company
        large_company_data = self.base_survey_data.copy()
        large_company_data['numEmployees'] = 5000
        
        small_result = self.scorer.calculate_risk_score(small_company_data)
        large_result = self.scorer.calculate_risk_score(large_company_data)
        
        # Larger company should have higher base risk due to complexity
        self.assertGreater(large_result['risk_score'], small_result['risk_score'])
        
        # Large company should have risk factor about complexity
        self.assertTrue(
            any('large organization' in factor.lower() for factor in large_result['risk_factors'])
        )
    
    def test_risk_level_classification(self):
        """Test that risk levels are correctly classified"""
        # Create scenarios for different risk levels
        
        # High risk scenario
        high_risk_data = {
            'organizationName': 'High Risk Corp',
            'industryType': 'Finance',  # High-risk industry
            'numEmployees': 5000,  # Large company
            'trainingFrequency': 'never',  # No training
            'dedicatedSecurityTeam': 'No',  # No security team
            'securityTools': [],  # No security tools
            'incidentLast12Months': 'Yes',  # Recent incidents
            'mfaUsage': 'No'  # No MFA
        }
        
        # Low risk scenario
        low_risk_data = {
            'organizationName': 'Low Risk Corp',
            'industryType': 'Education',  # Low-risk industry
            'numEmployees': 10,  # Small company
            'trainingFrequency': 'monthly',  # Regular training
            'dedicatedSecurityTeam': 'Yes',  # Has security team
            'securityTools': ['antivirus', 'firewall', 'backup', 'siem', 'email security'],
            'incidentLast12Months': 'No',  # No incidents
            'mfaUsage': 'Yes'  # Has MFA
        }
        
        high_result = self.scorer.calculate_risk_score(high_risk_data)
        low_result = self.scorer.calculate_risk_score(low_risk_data)
        
        # Verify risk level classifications
        self.assertEqual(high_result['risk_level'], 'HIGH')
        self.assertEqual(low_result['risk_level'], 'LOW')
        
        # High risk should have more recommendations
        self.assertGreater(len(high_result['recommendations']), len(low_result['recommendations']))
    
    def test_missing_fields_handled_gracefully(self):
        """Test that missing survey fields are handled with safe defaults"""
        incomplete_data = {
            'organizationName': 'Incomplete Corp',
            'industryType': 'Technology'
            # Missing most fields
        }
        
        result = self.scorer.calculate_risk_score(incomplete_data)
        
        # Should still return valid result
        self.assertIsInstance(result['risk_score'], float)
        self.assertIn(result['risk_level'], ['LOW', 'MEDIUM', 'HIGH'])
        self.assertIsInstance(result['recommendations'], list)
        self.assertEqual(result['organization_name'], 'Incomplete Corp')
    
    def test_invalid_industry_handled_gracefully(self):
        """Test that invalid industry types are handled gracefully"""
        invalid_industry_data = self.base_survey_data.copy()
        invalid_industry_data['industryType'] = 'InvalidIndustryType'
        
        result = self.scorer.calculate_risk_score(invalid_industry_data)
        
        # Should still return valid result
        self.assertIsInstance(result['risk_score'], float)
        self.assertIn(result['risk_level'], ['LOW', 'MEDIUM', 'HIGH'])
        
        # Should include unknown industry in risk factors
        self.assertTrue(
            any('unknown industry' in factor.lower() for factor in result['risk_factors'])
        )
    
    def test_score_within_bounds(self):
        """Test that risk scores are always within valid bounds"""
        # Test extreme scenarios to check bounds
        extreme_scenarios = [
            # Extremely high risk
            {
                'organizationName': 'Extreme High Risk',
                'industryType': 'Finance',
                'numEmployees': 10000,
                'trainingFrequency': 'never',
                'dedicatedSecurityTeam': 'No',
                'securityTools': [],
                'incidentLast12Months': 'Yes',
                'mfaUsage': 'No'
            },
            # Extremely low risk
            {
                'organizationName': 'Extreme Low Risk',
                'industryType': 'Education',
                'numEmployees': 5,
                'trainingFrequency': 'monthly',
                'dedicatedSecurityTeam': 'Yes',
                'securityTools': ['antivirus', 'firewall', 'backup', 'siem', 'monitoring', 'email security'],
                'incidentLast12Months': 'No',
                'mfaUsage': 'Yes'
            }
        ]
        
        for scenario in extreme_scenarios:
            result = self.scorer.calculate_risk_score(scenario)
            # Score should be within bounds
            self.assertGreaterEqual(result['risk_score'], 0)
            self.assertLessEqual(result['risk_score'], 100)
            # Should respect minimum floor
            self.assertGreaterEqual(result['risk_score'], self.scorer.min_score)
    
    def test_recommendation_deduplication(self):
        """Test that recommendations are properly deduplicated"""
        # Create scenario that might generate duplicate recommendations
        test_data = {
            'organizationName': 'Test Dedup Corp',
            'industryType': 'Technology',
            'numEmployees': 100,
            'trainingFrequency': 'never',
            'dedicatedSecurityTeam': 'No',
            'securityTools': [],
            'incidentLast12Months': 'No',
            'mfaUsage': 'No'
        }
        
        result = self.scorer.calculate_risk_score(test_data)
        
        # Check that recommendations list has no duplicates
        recommendations = result['recommendations']
        unique_recommendations = list(set(recommendations))
        
        self.assertEqual(len(recommendations), len(unique_recommendations))
    
    def test_error_handling_returns_safe_default(self):
        """Test that errors in calculation return safe default values"""
        # Mock an error in the calculation process
        with patch.object(self.scorer, '_assess_industry_risk', side_effect=Exception("Test error")):
            result = self.scorer.calculate_risk_score(self.base_survey_data)
            
            # Should return safe defaults
            self.assertEqual(result['risk_score'], 50.0)
            self.assertEqual(result['risk_level'], 'MEDIUM')
            self.assertIn('Assessment error - using default medium risk', result['risk_factors'])
            self.assertIn('Complete security assessment recommended', result['recommendations'])
    
    def test_risk_breakdown_completeness(self):
        """Test that risk breakdown includes all assessed factors"""
        result = self.scorer.calculate_risk_score(self.base_survey_data)
        
        expected_factors = [
            'industry', 'company_size', 'security_team', 'training', 
            'security_tools', 'recent_incidents', 'mfa'
        ]
        
        # All factors should be present in breakdown
        for factor in expected_factors:
            self.assertIn(factor, result['risk_breakdown'])
            self.assertIsInstance(result['risk_breakdown'][factor], (int, float))
    
    def test_timestamp_included(self):
        """Test that assessment includes timestamp"""
        result = self.scorer.calculate_risk_score(self.base_survey_data)
        
        self.assertIn('assessment_date', result)
        self.assertIsInstance(result['assessment_date'], str)
        # Should be ISO format timestamp
        from datetime import datetime
        try:
            datetime.fromisoformat(result['assessment_date'])
        except ValueError:
            self.fail("assessment_date is not in valid ISO format")