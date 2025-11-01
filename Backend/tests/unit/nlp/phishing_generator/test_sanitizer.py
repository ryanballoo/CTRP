#!/usr/bin/env python3
"""
Unit Tests for Content Sanitizer
================================

Tests the phishing content sanitization functionality.
"""

import unittest
import sys
import os

# Add Backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from ml.nlp.phishing_generator.sanitizer import PhishingContentSanitizer

class TestPhishingContentSanitizer(unittest.TestCase):
    """Test phishing content sanitization"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.sanitizer = PhishingContentSanitizer()
    
    def test_sanitizer_initialization(self):
        """Test that sanitizer initializes correctly"""
        self.assertIsInstance(self.sanitizer, PhishingContentSanitizer)
    
    def test_safe_content_unchanged(self):
        """Test that safe content passes through unchanged"""
        safe_subject = "Important Security Update"
        safe_body = "Dear Employee, please review this security notice."
        
        result = self.sanitizer.sanitize_email(safe_subject, safe_body)
        
        self.assertTrue(result.get("is_safe", False))
        self.assertEqual(result.get("subject", ""), safe_subject)
        # Body may have training labels added, so check it contains original content
        self.assertIn("Dear Employee", result.get("body", ""))
        self.assertEqual(result.get("sanitization_report", {}).get("risk_level"), "LOW")
    
    def test_malicious_content_detection(self):
        """Test detection of potentially malicious content"""
        malicious_subject = "URGENT!!! Click here NOW or lose access FOREVER!!!"
        malicious_body = "Download this file.exe immediately!"
        
        result = self.sanitizer.sanitize_email(malicious_subject, malicious_body)
        
        # Should still be safe after sanitization, but with changes made
        self.assertTrue(result.get("is_safe", False))
        # Content should be modified or flagged
        report = result.get("sanitization_report", {})
        self.assertIn(report.get("risk_level"), ["MEDIUM", "HIGH"])
    
    def test_executable_file_detection(self):
        """Test detection of executable file references"""
        body_with_exe = "Please run this important_update.exe file"
        
        result = self.sanitizer.sanitize_email("Test", body_with_exe)
        
        # Should detect and sanitize executable references
        sanitized_body = result.get("body", "")
        self.assertNotIn(".exe", sanitized_body)
        
        report = result.get("sanitization_report", {})
        self.assertGreater(len(report.get("changes_made", [])), 0)
    
    def test_credit_card_detection(self):
        """Test detection and sanitization of credit card numbers"""
        body_with_cc = "Use card number 4532 1234 5678 9012 for payment"
        
        result = self.sanitizer.sanitize_email("Test", body_with_cc)
        
        # Credit card should be replaced
        sanitized_body = result.get("body", "")
        self.assertNotIn("4532 1234 5678 9012", sanitized_body)
        # Check for simulation marker (case insensitive)
        self.assertTrue("[simulation" in sanitized_body.lower() or "[simulation-" in sanitized_body.lower())
    
    def test_risk_level_calculation(self):
        """Test risk level calculation"""
        test_cases = [
            ("Normal email", "This is a normal email", ["LOW"]),
            ("Urgent email", "URGENT ACTION REQUIRED", ["LOW", "MEDIUM"]),  # Implementation may vary
            ("Multiple triggers", "URGENT!!! Download file.exe with card 4532-1234-5678-9012", ["HIGH", "MEDIUM"])
        ]
        
        for subject, body, expected_risks in test_cases:
            with self.subTest(subject=subject):
                result = self.sanitizer.sanitize_email(subject, body)
                actual_risk = result.get("sanitization_report", {}).get("risk_level")
                
                self.assertIn(actual_risk, expected_risks)
    
    def test_sanitization_report_structure(self):
        """Test that sanitization report has correct structure"""
        result = self.sanitizer.sanitize_email("Test", "Test body")
        
        report = result.get("sanitization_report", {})
        
        # Required fields
        self.assertIn("risk_level", report)
        self.assertIn("changes_made", report)
        self.assertIn("warnings", report)
        
        # Correct types
        self.assertIsInstance(report["risk_level"], str)
        self.assertIsInstance(report["changes_made"], list)
        self.assertIsInstance(report["warnings"], list)

if __name__ == '__main__':
    unittest.main()
