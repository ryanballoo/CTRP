"""
Phishing Email Generation Module
================================

LLaMA 3 (7B Instruct) powered phishing email generation for cybersecurity simulations.

Components:
- llama3_handler: Ollama API integration for LLM inference
- prompt_templates: Structured prompts for different phishing scenarios  
- sanitizer: Safety filtering and content sanitization

This module generates realistic, sanitized phishing emails for training purposes only.
All generated content is filtered to remove actual harmful elements while maintaining
educational value for cybersecurity awareness training.
"""

__version__ = "1.0.0"
__author__ = "CyberNest Team"

from .llama3_handler import LLaMA3Handler
from .prompt_templates import PhishingPromptTemplates
from .sanitizer import PhishingContentSanitizer

__all__ = [
    'LLaMA3Handler',
    'PhishingPromptTemplates', 
    'PhishingContentSanitizer'
]