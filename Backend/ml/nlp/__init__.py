"""
NLP Module for Email Generation
===============================

Natural Language Processing components for phishing simulation emails:
- Email Generator: BERT/GPT-based email generation
- Content Analyzer: NLP analysis of phishing content
- Templates: Pre-built email templates and patterns
"""

from .email_generator import PhishingEmailGenerator
from .content_analyzer import ContentAnalyzer
from .templates import EmailTemplateManager

__all__ = [
    'PhishingEmailGenerator',
    'ContentAnalyzer',
    'EmailTemplateManager'
]