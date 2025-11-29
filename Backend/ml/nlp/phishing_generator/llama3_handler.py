"""
LLaMA 3 Handler for Phishing Email Generation
=============================================

Handles communication with Ollama API for LLaMA 3 (8B) inference with Gemma fallback.
Provides structured phishing email generation with proper error handling and retry logic.
"""

import json
import logging
import requests
from typing import Dict, Optional, Union
from datetime import datetime
import time

logger = logging.getLogger(__name__)

class LLaMA3Handler:
    """
    Handler for LLaMA 3 (8B) model via Ollama API with Gemma fallback
    
    Provides methods to generate phishing emails using structured prompts
    with appropriate safety measures and error handling.
    """
    
    def __init__(self, 
                 ollama_host: str = "http://localhost:11434",
                 model_name: str = "llama3:8b",
                 max_retries: int = 3,
                 timeout: int = 180):
        """
        Initialize LLaMA 3 handler
        
        Args:
            ollama_host: Ollama server endpoint
            model_name: LLaMA model identifier (will auto-fallback to available models)
            max_retries: Maximum retry attempts for failed requests
            timeout: Request timeout in seconds
        """
        self.ollama_host = ollama_host.rstrip('/')
        self.model_name = model_name
        self.max_retries = max_retries
        self.timeout = timeout
        self.api_endpoint = f"{self.ollama_host}/api/generate"
        self.available_models = []
        
        # Initialize and find best available model
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize handler and determine best available model"""
        try:
            # Get available models
            response = requests.get(f"{self.ollama_host}/api/tags", timeout=10)
            if response.status_code == 200:
                models_data = response.json()
                self.available_models = [model["name"] for model in models_data.get("models", [])]
                
                # Check if preferred model is available
                if self.model_name in self.available_models:
                    logger.info(f"Using preferred model: {self.model_name}")
                    return
                
                # Fallback logic - prefer LLaMA models, then Gemma
                fallback_order = [
                    "llama3:8b", "llama3", 
                    "gemma3:4b-it-q4_K_M", "gemma:2b"
                ]
                
                for fallback_model in fallback_order:
                    if fallback_model in self.available_models:
                        logger.warning(f"Model '{self.model_name}' not available, using fallback: {fallback_model}")
                        self.model_name = fallback_model
                        return
                
                # If no known models, use first available
                if self.available_models:
                    self.model_name = self.available_models[0]
                    logger.warning(f"Using first available model: {self.model_name}")
                else:
                    logger.error("No models available in Ollama")
                    
        except Exception as e:
            logger.error(f"Failed to initialize model: {e}")
        
    def check_model_availability(self) -> bool:
        """
        Check if the LLaMA 3 model is available in Ollama
        
        Returns:
            bool: True if model is available, False otherwise
        """
        try:
            response = requests.get(f"{self.ollama_host}/api/tags", timeout=10)
            if response.status_code == 200:
                models = response.json().get('models', [])
                available_models = [model['name'] for model in models]
                return self.model_name in available_models
            return False
        except Exception as e:
            logger.error(f"Failed to check model availability: {e}")
            return False
    
    def generate_phishing_email(self, 
                              prompt: str,
                              temperature: float = 0.7,
                              max_tokens: int = 1000) -> Dict[str, Union[str, bool]]:
        """
        Generate a phishing email using LLaMA 3
        
        Args:
            prompt: Structured prompt for phishing email generation
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Dict containing generation result:
            {
                "success": bool,
                "subject": str,
                "body": str,
                "metadata": dict,
                "error": str (if failed)
            }
        """
        if not self.check_model_availability():
            return {
                "success": False,
                "error": f"Model {self.model_name} not available in Ollama"
            }
        
        # Construct request payload
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "stop": ["[END]", "Human:", "Assistant:"]
            }
        }
        
        # Attempt generation with retries
        for attempt in range(self.max_retries):
            try:
                logger.info(f"🚀 Generating phishing email (attempt {attempt + 1}/{self.max_retries})")
                logger.info(f"📤 PROMPT SENT TO LLAMA ({len(prompt)} chars):")
                logger.info(f"📝 PROMPT: {prompt[:500]}...")  # First 500 chars
                logger.info(f"🔧 MODEL: {self.model_name}, TEMP: {temperature}, MAX_TOKENS: {max_tokens}")
                
                response = requests.post(
                    self.api_endpoint,
                    json=payload,
                    timeout=self.timeout,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    generated_text = result.get("response", "")
                    logger.info(f"📬 OLLAMA RESPONSE STATUS: {response.status_code}")
                    logger.info(f"📝 RAW RESPONSE LENGTH: {len(generated_text)} chars")
                    
                    if generated_text.strip():
                        return self._parse_generated_email(generated_text)
                    else:
                        logger.warning(f"❌ Empty response on attempt {attempt + 1}")
                        logger.warning(f"📝 Full result: {result}")
                        
                else:
                    logger.error(f"❌ Ollama API error {response.status_code}: {response.text}")
                    
            except requests.exceptions.Timeout:
                logger.warning(f"Request timeout on attempt {attempt + 1}")
                
            except requests.exceptions.ConnectionError:
                logger.error(f"Connection failed to Ollama server on attempt {attempt + 1}")
                
            except Exception as e:
                logger.error(f"Unexpected error on attempt {attempt + 1}: {e}")
                
            # Wait before retry (exponential backoff)
            if attempt < self.max_retries - 1:
                wait_time = 2 ** attempt
                logger.info(f"Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
        
        return {
            "success": False,
            "error": f"Failed to generate email after {self.max_retries} attempts"
        }
    
    def _parse_generated_email(self, generated_text: str) -> Dict[str, Union[str, bool]]:
        """
        Parse the generated text to extract subject and body
        
        Args:
            generated_text: Raw output from LLaMA 3
            
        Returns:
            Dict with parsed email components
        """
        try:
            # DEBUG: Log the raw response for analysis
            logger.info(f"🔍 RAW LLAMA RESPONSE ({len(generated_text)} chars):")
            logger.info(f"📝 RESPONSE START: {repr(generated_text[:200])}")
            logger.info(f"📝 RESPONSE END: {repr(generated_text[-200:])}")
            logger.info(f"📝 FULL RESPONSE: {generated_text}")
            
            # Try to parse structured JSON response first
            if generated_text.strip().startswith('{'):
                logger.info("🔍 Attempting JSON parsing...")
                parsed = json.loads(generated_text.strip())
                logger.info(f"✅ JSON parsed successfully: {parsed}")
                return {
                    "success": True,
                    "subject": parsed.get("subject", "").strip(),
                    "body": parsed.get("body", "").strip(),
                    "metadata": {
                        "model": self.model_name,
                        "generated_at": datetime.utcnow().isoformat(),
                        "raw_length": len(generated_text)
                    }
                }
            
            # Fallback: Parse unstructured text
            logger.info("🔍 Attempting unstructured text parsing...")
            lines = [line.strip() for line in generated_text.split('\n') if line.strip()]
            logger.info(f"📝 Split into {len(lines)} non-empty lines:")
            for i, line in enumerate(lines[:10]):  # Show first 10 lines
                logger.info(f"   Line {i}: {repr(line)}")
            
            subject = ""
            body_lines = []
            body_started = False
            
            for i, line in enumerate(lines):
                logger.info(f"🔍 Processing line {i}: {repr(line)}")
                # Look for subject indicators
                if any(indicator in line.lower() for indicator in ["subject:", "subj:", "title:"]):
                    subject = line.split(':', 1)[-1].strip()
                    logger.info(f"✅ Found subject: {repr(subject)}")
                # Look for body indicators or start collecting body
                elif any(indicator in line.lower() for indicator in ["body:", "content:", "message:"]):
                    body_started = True
                    body_content = line.split(':', 1)[-1].strip()
                    logger.info(f"✅ Body started, content: {repr(body_content)}")
                    if body_content:
                        body_lines.append(body_content)
                elif body_started or (not subject and len(line) > 10):
                    body_lines.append(line)
                    logger.info(f"📝 Added to body: {repr(line)}")
                elif not subject and len(line) < 100:  # Likely a subject line
                    subject = line
                    logger.info(f"✅ Using as subject (no marker): {repr(subject)}")
            
            # If no clear subject found, use first line as subject
            if not subject and body_lines:
                subject = body_lines.pop(0)
                logger.info(f"✅ Using first body line as subject: {repr(subject)}")
            
            body = '\n\n'.join(body_lines)
            logger.info(f"📝 Final parsed - Subject: {repr(subject)}, Body length: {len(body)}")
            logger.info(f"📝 Final body: {repr(body[:200])}")  # First 200 chars of body
            
            # Ensure we have both subject and body
            if not subject or not body:
                logger.warning(f"❌ Missing content - Subject: {repr(subject)}, Body: {repr(body)}")
                logger.warning(f"📝 Original text was: {repr(generated_text)}")
                
                # Create fallback content based on what we have
                if not subject:
                    subject = "Important Security Notice"
                if not body:
                    body = "Please review this important security notification. This is a training simulation for cybersecurity awareness."
                
                logger.info(f"✅ Using fallback - Subject: {repr(subject)}, Body: {repr(body[:100])}...")
                
                return {
                    "success": True,
                    "subject": subject,
                    "body": body,
                    "metadata": {
                        "model": self.model_name,
                        "generated_at": datetime.utcnow().isoformat(),
                        "parsing_method": "emergency_fallback",
                        "raw_length": len(generated_text)
                    }
                }
            
            return {
                "success": True,
                "subject": subject[:200],  # Limit subject length
                "body": body[:2000],       # Limit body length
                "metadata": {
                    "model": self.model_name,
                    "generated_at": datetime.utcnow().isoformat(),
                    "parsing_method": "fallback",
                    "raw_length": len(generated_text)
                }
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            return {
                "success": False,
                "error": f"Failed to parse generated content: {str(e)}"
            }
        except Exception as e:
            logger.error(f"Unexpected parsing error: {e}")
            return {
                "success": False,
                "error": f"Parsing error: {str(e)}"
            }
    
    def test_connection(self) -> Dict[str, Union[str, bool]]:
        """
        Test connection to Ollama server
        
        Returns:
            Dict with connection test results
        """
        try:
            response = requests.get(f"{self.ollama_host}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                return {
                    "success": True,
                    "message": f"Connected to Ollama server, {len(models)} models available",
                    "model_available": self.model_name in [m['name'] for m in models]
                }
            else:
                return {
                    "success": False,
                    "error": f"Ollama server responded with status {response.status_code}"
                }
        except Exception as e:
            return {
                "success": False,
                "error": f"Connection failed: {str(e)}"
            }