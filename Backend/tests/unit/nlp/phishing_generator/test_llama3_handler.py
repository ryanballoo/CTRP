"""
Unit Tests for LLaMA 3 Handler
==============================

Tests for the phishing email generation using LLaMA 3 via Ollama API.
Includes mocked tests to avoid requiring actual Ollama service during testing.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import json
import requests
from datetime import datetime

import sys
import os

from ml.nlp.phishing_generator.llama3_handler import LLaMA3Handler


class TestLLaMA3Handler(unittest.TestCase):
    """Test cases for LLaMA3Handler"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.handler = LLaMA3Handler(
            ollama_host="http://localhost:11434",
            model_name="llama3:8b"
        )
    
    @patch('requests.get')
    def test_check_model_availability_success(self, mock_get):
        """Test successful model availability check"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "models": [
                {"name": "llama3:8b"},
                {"name": "mistral:7b"}
            ]
        }
        mock_get.return_value = mock_response
        
        result = self.handler.check_model_availability()
        
        self.assertTrue(result)
        mock_get.assert_called_once_with("http://localhost:11434/api/tags", timeout=10)
    
    @patch('requests.get')
    def test_check_model_availability_not_found(self, mock_get):
        """Test model not available"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "models": [
                {"name": "mistral:7b"},
                {"name": "codellama:7b"}
            ]
        }
        mock_get.return_value = mock_response
        
        result = self.handler.check_model_availability()
        
        self.assertFalse(result)
    
    @patch('requests.get')
    def test_check_model_availability_connection_error(self, mock_get):
        """Test connection error during availability check"""
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")
        
        result = self.handler.check_model_availability()
        
        self.assertFalse(result)
    
    @patch.object(LLaMA3Handler, 'check_model_availability')
    @patch('requests.post')
    def test_generate_phishing_email_success_json(self, mock_post, mock_check):
        """Test successful phishing email generation with JSON response"""
        mock_check.return_value = True
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "response": json.dumps({
                "subject": "Urgent: Invoice Verification Required",
                "body": "Dear team, please verify the attached invoice immediately."
            })
        }
        mock_post.return_value = mock_response
        
        result = self.handler.generate_phishing_email("Test prompt")
        
        self.assertTrue(result["success"])
        self.assertEqual(result["subject"], "Urgent: Invoice Verification Required")
        self.assertEqual(result["body"], "Dear team, please verify the attached invoice immediately.")
        self.assertIn("metadata", result)
    
    @patch.object(LLaMA3Handler, 'check_model_availability')
    @patch('requests.post')
    def test_generate_phishing_email_success_unstructured(self, mock_post, mock_check):
        """Test successful generation with unstructured text response"""
        mock_check.return_value = True
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "response": "Subject: Account Security Alert\n\nBody: Dear user, your account needs immediate verification.\n\nPlease click the link below to verify your account.\n\nThis is additional body content."
        }
        mock_post.return_value = mock_response
        
        result = self.handler.generate_phishing_email("Test prompt")
        
        self.assertTrue(result["success"])
        self.assertEqual(result["subject"], "Account Security Alert")
        self.assertIn("Dear user", result["body"])
    
    @patch.object(LLaMA3Handler, 'check_model_availability')
    def test_generate_phishing_email_model_unavailable(self, mock_check):
        """Test generation when model is not available"""
        mock_check.return_value = False
        
        result = self.handler.generate_phishing_email("Test prompt")
        
        self.assertFalse(result["success"])
        self.assertIn("not available", result["error"])
    
    @patch.object(LLaMA3Handler, 'check_model_availability')
    @patch('requests.post')
    def test_generate_phishing_email_api_error(self, mock_post, mock_check):
        """Test generation with API error"""
        mock_check.return_value = True
        
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_post.return_value = mock_response
        
        result = self.handler.generate_phishing_email("Test prompt")
        
        self.assertFalse(result["success"])
        self.assertIn("Failed to generate", result["error"])
    
    @patch.object(LLaMA3Handler, 'check_model_availability')
    @patch('requests.post')
    def test_generate_phishing_email_timeout(self, mock_post, mock_check):
        """Test generation with timeout"""
        mock_check.return_value = True
        mock_post.side_effect = requests.exceptions.Timeout("Request timeout")
        
        result = self.handler.generate_phishing_email("Test prompt")
        
        self.assertFalse(result["success"])
        self.assertIn("Failed to generate", result["error"])
    
    @patch('requests.get')
    def test_test_connection_success(self, mock_get):
        """Test successful connection test"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "models": [
                {"name": "llama3:8b"},
                {"name": "mistral:7b"}
            ]
        }
        mock_get.return_value = mock_response
        
        result = self.handler.test_connection()
        
        self.assertTrue(result["success"])
        self.assertIn("Connected to Ollama", result["message"])
        self.assertTrue(result["model_available"])
    
    @patch('requests.get')
    def test_test_connection_failure(self, mock_get):
        """Test connection test failure"""
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")
        
        result = self.handler.test_connection()
        
        self.assertFalse(result["success"])
        self.assertIn("Connection failed", result["error"])
    
    def test_parse_generated_email_json_format(self):
        """Test parsing of JSON formatted email"""
        json_text = '{"subject": "Test Subject", "body": "Test Body"}'
        
        result = self.handler._parse_generated_email(json_text)
        
        self.assertTrue(result["success"])
        self.assertEqual(result["subject"], "Test Subject")
        self.assertEqual(result["body"], "Test Body")
    
    def test_parse_generated_email_structured_text(self):
        """Test parsing of structured text format"""
        text = "Subject: Important Notice\n\nBody: This is the email body content."
        
        result = self.handler._parse_generated_email(text)
        
        self.assertTrue(result["success"])
        self.assertEqual(result["subject"], "Important Notice")
        self.assertEqual(result["body"], "This is the email body content.")
    
    def test_parse_generated_email_invalid_json(self):
        """Test parsing of invalid JSON"""
        invalid_json = '{"subject": "Test", "body": incomplete'
        
        result = self.handler._parse_generated_email(invalid_json)
        
        self.assertFalse(result["success"])
        self.assertIn("Failed to parse", result["error"])
    
    def test_parse_generated_email_empty_content(self):
        """Test parsing of empty content - should use fallback content"""
        result = self.handler._parse_generated_email("")
        
        # The implementation provides fallback content for empty input
        self.assertTrue(result["success"])
        self.assertEqual(result["subject"], "Important Security Notice")
        self.assertIn("training simulation", result["body"])
        self.assertEqual(result["metadata"]["parsing_method"], "emergency_fallback")


if __name__ == '__main__':
    unittest.main()