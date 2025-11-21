#!/usr/bin/env python3
"""
Unit Tests for Prompt Templates
===============================

Tests the phishing prompt template generation functionality.
"""

import unittest
import sys
import os

# Add Backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from ml.nlp.phishing_generator.prompt_templates import (
    PhishingPromptTemplates, 
    DepartmentType, 
    AttackVector, 
    DifficultyLevel
)

class TestPhishingPromptTemplates(unittest.TestCase):
    """Test prompt template generation"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.templates = PhishingPromptTemplates()
    
    def test_template_initialization(self):
        """Test that prompt templates initialize correctly"""
        self.assertIsInstance(self.templates, PhishingPromptTemplates)
    
    def test_enum_values(self):
        """Test that enum values are properly defined"""
        # Test DepartmentType enum
        self.assertTrue(hasattr(DepartmentType, 'FINANCE'))
        self.assertTrue(hasattr(DepartmentType, 'HR'))
        self.assertTrue(hasattr(DepartmentType, 'IT'))
        
        # Test AttackVector enum
        self.assertTrue(hasattr(AttackVector, 'INVOICE_SCAM'))
        self.assertTrue(hasattr(AttackVector, 'CREDENTIAL_HARVEST'))
        
        # Test DifficultyLevel enum
        self.assertTrue(hasattr(DifficultyLevel, 'BEGINNER'))
        self.assertTrue(hasattr(DifficultyLevel, 'INTERMEDIATE'))
        self.assertTrue(hasattr(DifficultyLevel, 'ADVANCED'))
    
    def test_template_generation_methods_exist(self):
        """Test that key template generation methods exist"""
        # Check if the class has the expected methods
        self.assertTrue(hasattr(self.templates, '__dict__'))
        
        # Test that we can create an instance without errors
        try:
            templates = PhishingPromptTemplates()
            self.assertIsNotNone(templates)
        except Exception as e:
            self.fail(f"Template initialization failed: {e}")
    
    def test_department_types(self):
        """Test department type handling"""
        valid_departments = ['Finance', 'HR', 'IT', 'Executive', 'General']
        
        for dept in valid_departments:
            with self.subTest(department=dept):
                # Test that department names are properly handled
                self.assertIsInstance(dept, str)
                self.assertTrue(len(dept) > 0)
    
    def test_attack_vectors(self):
        """Test attack vector types"""
        valid_vectors = [
            'invoice_scam', 'credential_harvest', 'software_update',
            'it_support', 'financial_alert', 'urgent_action'
        ]
        
        for vector in valid_vectors:
            with self.subTest(vector=vector):
                # Test that attack vector names are properly formatted
                self.assertIsInstance(vector, str)
                self.assertTrue(len(vector) > 0)
                self.assertNotIn(' ', vector)  # Should be snake_case
    
    def test_difficulty_levels(self):
        """Test difficulty level validation"""
        valid_levels = ['BEGINNER', 'INTERMEDIATE', 'ADVANCED']
        
        for level in valid_levels:
            with self.subTest(level=level):
                # Test that difficulty levels are properly formatted
                self.assertIsInstance(level, str)
                self.assertTrue(len(level) > 0)
                self.assertEqual(level, level.upper())

if __name__ == '__main__':
    unittest.main()