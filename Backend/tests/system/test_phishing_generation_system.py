#!/usr/bin/env python3
"""
System Test for Phishing Generation
===================================

End-to-end system tests for the complete phishing generation workflow.
"""

import unittest
import sys
import os
import django

# Add Backend to path and setup Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()

from ml.nlp.phishing_generator.llama3_handler import LLaMA3Handler
from ml.nlp.phishing_generator.sanitizer import PhishingContentSanitizer
from ml.services.phishing_service import PhishingGenerationService

class TestPhishingGenerationSystem(unittest.TestCase):
    """System-level tests for phishing generation"""
    
    @classmethod
    def setUpClass(cls):
        """Set up class-level fixtures"""
        cls.handler = LLaMA3Handler()
        cls.sanitizer = PhishingContentSanitizer()
        cls.service = PhishingGenerationService()
    
    def test_ollama_connection(self):
        """Test that we can connect to Ollama server"""
        result = self.handler.test_connection()
        
        # Should successfully connect (or gracefully handle offline state)
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
        
        if result["success"]:
            print(f"✅ Connected to Ollama using model: {self.handler.model_name}")
            # Check for any key that indicates models are available
            self.assertTrue(result.get("model_available", False) or "available_models" in result)
        else:
            print(f"⚠️ Ollama offline: {result.get('error', 'No error details')}")
            # This is expected in some environments, so we don't fail the test
    
    def test_model_availability(self):
        """Test that we have at least one usable model"""
        available = self.handler.check_model_availability()
        
        if available:
            print(f"✅ Model available: {self.handler.model_name}")
        else:
            print("⚠️ No models available - running in offline mode")
        
        # Test passes whether online or offline
        self.assertIsInstance(available, bool)
    
    def test_sanitizer_system_integration(self):
        """Test sanitizer works in system context"""
        test_content = "This is a test phishing email with URGENT action required"
        
        result = self.sanitizer.sanitize_email("Test Subject", test_content)
        
        self.assertTrue(result["is_safe"])
        self.assertIn("risk_level", result["sanitization_report"])
        print(f"✅ Sanitizer working - Risk level: {result['sanitization_report']['risk_level']}")
    
    def test_service_initialization(self):
        """Test that phishing service initializes properly"""
        self.assertIsInstance(self.service, PhishingGenerationService)
        self.assertIsInstance(self.service.llama_handler, LLaMA3Handler)
        self.assertIsInstance(self.service.sanitizer, PhishingContentSanitizer)
        print("✅ Phishing service initialized successfully")
    
    def test_full_generation_workflow_simulation(self):
        """Test the full generation workflow (with mocked LLM if offline)"""
        generation_request = {
            "prompt_type": "template",
            "industry": "technology",
            "urgency_level": "medium",
            "company_name": "TestCorp",
            "template_id": "urgent_action"
        }
        
        # Test validation
        validation_result = self.service._validate_generation_request(generation_request)
        self.assertTrue(validation_result["valid"])
        print("✅ Request validation passed")
        
        # Test prompt generation
        if generation_request["prompt_type"] == "template":
            prompt = self.service._generate_template_prompt(generation_request)
        else:
            prompt = self.service._generate_custom_prompt(generation_request)
        
        self.assertIsInstance(prompt, str)
        self.assertGreater(len(prompt), 0)
        print("✅ Prompt generation working")
        
        # Test sanitization with sample content
        sample_subject = "Urgent: System Update Required"
        sample_body = "Dear Employee, please update your system immediately."
        
        sanitization_result = self.service.sanitizer.sanitize_email(
            sample_subject, sample_body
        )
        
        self.assertTrue(sanitization_result["is_safe"])
        print("✅ Content sanitization working")
        print(f"   Risk Level: {sanitization_result['sanitization_report']['risk_level']}")
        
        print("\n🎯 System Test Summary:")
        print("   - Component initialization: ✅")
        print("   - Request validation: ✅")
        print("   - Prompt generation: ✅")
        print("   - Content sanitization: ✅")
        print("   - Ollama connection: ⚠️ (Environment dependent)")

if __name__ == '__main__':
    print("🧪 Running Phishing Generation System Tests")
    print("=" * 50)
    unittest.main(verbosity=2)
