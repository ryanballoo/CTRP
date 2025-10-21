"""
Phishing Content Sanitizer
==========================

Safety filtering and content sanitization for generated phishing emails.
Removes harmful elements while maintaining educational value for cybersecurity training.
"""

import re
import logging
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class PhishingContentSanitizer:
    """
    Sanitizes generated phishing content to ensure safety while maintaining educational value
    """
    
    def __init__(self):
        self.url_patterns = self._compile_url_patterns()
        self.suspicious_patterns = self._compile_suspicious_patterns()
        self.blocked_words = self._get_blocked_words()
        self.replacement_urls = self._get_replacement_urls()
        
    def sanitize_email(self, subject: str, body: str) -> Dict[str, any]:
        """
        Sanitize a generated phishing email for safety
        
        Args:
            subject: Email subject line
            body: Email body content
            
        Returns:
            Dict containing sanitized content and safety report
        """
        sanitization_report = {
            "changes_made": [],
            "risk_level": "LOW",
            "warnings": [],
            "blocked_content": []
        }
        
        # Sanitize subject
        clean_subject, subject_changes = self._sanitize_text(subject, context="subject")
        sanitization_report["changes_made"].extend(subject_changes)
        
        # Sanitize body  
        clean_body, body_changes = self._sanitize_text(body, context="body")
        sanitization_report["changes_made"].extend(body_changes)
        
        # Additional body-specific sanitization
        clean_body, additional_changes = self._sanitize_body_content(clean_body)
        sanitization_report["changes_made"].extend(additional_changes)
        
        # Risk assessment
        sanitization_report["risk_level"] = self._assess_risk_level(sanitization_report["changes_made"])
        
        # Add training labels
        clean_body = self._add_training_labels(clean_body)
        
        # Final validation
        is_safe, validation_warnings = self._validate_safety(clean_subject, clean_body)
        sanitization_report["warnings"] = validation_warnings
        
        if not is_safe:
            sanitization_report["risk_level"] = "HIGH"
            logger.warning("Generated content failed safety validation")
        
        return {
            "subject": clean_subject,
            "body": clean_body,
            "sanitization_report": sanitization_report,
            "is_safe": is_safe
        }
    
    def _sanitize_text(self, text: str, context: str = "general") -> Tuple[str, List[str]]:
        """
        Sanitize text content by removing/replacing harmful elements
        
        Args:
            text: Input text to sanitize
            context: Context of the text (subject, body, etc.)
            
        Returns:
            Tuple of (sanitized_text, list_of_changes_made)
        """
        changes_made = []
        sanitized = text
        
        # Remove/replace URLs
        sanitized, url_changes = self._sanitize_urls(sanitized)
        changes_made.extend(url_changes)
        
        # Remove blocked words/phrases
        sanitized, blocked_changes = self._remove_blocked_content(sanitized)
        changes_made.extend(blocked_changes)
        
        # Replace suspicious patterns
        sanitized, pattern_changes = self._replace_suspicious_patterns(sanitized)
        changes_made.extend(pattern_changes)
        
        # Clean excessive formatting
        sanitized = self._clean_formatting(sanitized)
        
        # Validate length
        if context == "subject" and len(sanitized) > 200:
            sanitized = sanitized[:197] + "..."
            changes_made.append("Truncated subject line to 200 characters")
        elif context == "body" and len(sanitized) > 5000:
            sanitized = sanitized[:4997] + "..."
            changes_made.append("Truncated body content to 5000 characters")
            
        return sanitized, changes_made
    
    def _sanitize_urls(self, text: str) -> Tuple[str, List[str]]:
        """Remove and replace URLs with safe placeholders"""
        changes_made = []
        
        # Find all URLs using multiple patterns
        urls_found = []
        for pattern in self.url_patterns:
            urls_found.extend(re.finditer(pattern, text))
        
        # Sort by position (reverse order to maintain indices during replacement)
        urls_found.sort(key=lambda x: x.start(), reverse=True)
        
        sanitized = text
        for match in urls_found:
            original_url = match.group()
            replacement = self._get_safe_url_replacement(original_url)
            
            sanitized = sanitized[:match.start()] + replacement + sanitized[match.end():]
            changes_made.append(f"Replaced URL '{original_url}' with '{replacement}'")
        
        return sanitized, changes_made
    
    def _get_safe_url_replacement(self, original_url: str) -> str:
        """Get appropriate replacement for a URL"""
        url_lower = original_url.lower()
        
        # Determine replacement based on URL characteristics
        if any(domain in url_lower for domain in ['login', 'signin', 'auth']):
            return "[SIMULATION-LOGIN-LINK]"
        elif any(term in url_lower for term in ['download', 'attachment', 'file']):
            return "[SIMULATION-DOWNLOAD-LINK]"
        elif any(term in url_lower for term in ['verify', 'confirm', 'validate']):
            return "[SIMULATION-VERIFICATION-LINK]"
        elif any(term in url_lower for term in ['update', 'change', 'modify']):
            return "[SIMULATION-UPDATE-LINK]"
        else:
            return "[SIMULATION-LINK]"
    
    def _remove_blocked_content(self, text: str) -> Tuple[str, List[str]]:
        """Remove explicitly blocked words and phrases"""
        changes_made = []
        sanitized = text
        
        for blocked_word in self.blocked_words:
            if blocked_word.lower() in sanitized.lower():
                # Case-insensitive replacement
                pattern = re.compile(re.escape(blocked_word), re.IGNORECASE)
                sanitized = pattern.sub("[BLOCKED-CONTENT]", sanitized)
                changes_made.append(f"Blocked harmful content: '{blocked_word}'")
        
        return sanitized, changes_made
    
    def _replace_suspicious_patterns(self, text: str) -> Tuple[str, List[str]]:
        """Replace suspicious patterns with safe alternatives"""
        changes_made = []
        sanitized = text
        
        for pattern_name, (pattern, replacement) in self.suspicious_patterns.items():
            matches = re.findall(pattern, sanitized, re.IGNORECASE)
            if matches:
                sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)
                changes_made.append(f"Replaced suspicious pattern: {pattern_name}")
        
        return sanitized, changes_made
    
    def _sanitize_body_content(self, body: str) -> Tuple[str, List[str]]:
        """Additional body-specific sanitization"""
        changes_made = []
        sanitized = body
        
        # Remove excessive capitalization (possible spam indicator)
        if re.search(r'[A-Z]{10,}', sanitized):
            sanitized = re.sub(r'[A-Z]{10,}', 
                             lambda m: m.group()[:5] + m.group()[5:].lower(), 
                             sanitized)
            changes_made.append("Reduced excessive capitalization")
        
        # Replace email addresses with placeholders
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        if re.search(email_pattern, sanitized):
            sanitized = re.sub(email_pattern, '[SIMULATION-EMAIL]', sanitized)
            changes_made.append("Replaced email addresses with placeholders")
        
        # Replace phone numbers with placeholders
        phone_pattern = r'(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}'
        if re.search(phone_pattern, sanitized):
            sanitized = re.sub(phone_pattern, '[SIMULATION-PHONE]', sanitized)
            changes_made.append("Replaced phone numbers with placeholders")
        
        return sanitized, changes_made
    
    def _add_training_labels(self, body: str) -> str:
        """Add subtle training indicators to the email"""
        training_footer = "\n\n[This is a cybersecurity [training simulation]]"
        
        # Add footer if not already present
        if "[training simulation]" not in body.lower():
            return body + training_footer
        
        return body
    
    def _clean_formatting(self, text: str) -> str:
        """Clean excessive or malicious formatting"""
        # Remove excessive whitespace
        cleaned = re.sub(r'\n{3,}', '\n\n', text)
        cleaned = re.sub(r' {3,}', ' ', cleaned)
        
        # Remove potential HTML/script tags (basic protection)
        cleaned = re.sub(r'<[^>]+>', '', cleaned)
        
        # Remove control characters except common ones
        cleaned = ''.join(char for char in cleaned if ord(char) >= 32 or char in '\n\r\t')
        
        return cleaned.strip()
    
    def _assess_risk_level(self, changes_made: List[str]) -> str:
        """Assess risk level based on sanitization changes"""
        if not changes_made:
            return "LOW"
        
        high_risk_indicators = ["Blocked harmful content", "Replaced URL", "suspicious pattern"]
        medium_risk_count = 0
        
        for change in changes_made:
            if any(indicator in change for indicator in high_risk_indicators):
                return "HIGH"
            if any(term in change.lower() for term in ["replaced", "removed", "truncated"]):
                medium_risk_count += 1
        
        return "MEDIUM" if medium_risk_count > 2 else "LOW"
    
    def _validate_safety(self, subject: str, body: str) -> Tuple[bool, List[str]]:
        """Final safety validation of sanitized content"""
        warnings = []
        
        # Check for remaining URLs
        url_check = re.search(r'https?://[^\s]+', subject + " " + body)
        if url_check:
            warnings.append("Potential unsanitized URL detected")
        
        # Check for personal information patterns  
        if re.search(r'\b\d{3}-\d{2}-\d{4}\b', subject + " " + body):  # SSN pattern
            warnings.append("Potential personal information detected")
        
        # Check for executable file extensions
        dangerous_extensions = ['exe', 'bat', 'scr', 'com', 'pif', 'vbs', 'js']
        content_lower = (subject + " " + body).lower()
        for ext in dangerous_extensions:
            if f'.{ext}' in content_lower:
                warnings.append(f"Reference to potentially dangerous file type: .{ext}")
        
        # Check minimum safety requirements
        has_simulation_markers = any(marker in body.lower() for marker in 
                                   ['[simulation-link]', '[training simulation]', 'training purposes'])
        
        if not has_simulation_markers:
            warnings.append("Missing required training simulation markers")
        
        is_safe = len(warnings) == 0
        return is_safe, warnings
    
    def _compile_url_patterns(self) -> List[re.Pattern]:
        """Compile regex patterns for URL detection"""
        patterns = [
            r'https?://[^\s<>"\']+',  # Standard URLs
            r'www\.[^\s<>"\']+',      # www. links
            r'ftp://[^\s<>"\']+',     # FTP links
            r'\b[a-zA-Z0-9.-]+\.(com|org|net|edu|gov|mil|int|co|io|ly|me|tv)\b[^\s]*'  # Domain patterns
        ]
        return [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
    
    def _compile_suspicious_patterns(self) -> Dict[str, Tuple[str, str]]:
        """Compile patterns for suspicious content replacement"""
        return {
            "executable_references": (r'\b\w+\.(exe|bat|scr|com|pif|vbs|js)\b', '[SIMULATION-FILE]'),
            "credit_cards": (r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', '[SIMULATION-CARD-NUMBER]'),
            "bank_accounts": (r'\b\d{8,12}\b', '[SIMULATION-ACCOUNT-NUMBER]'),
            # Temporarily disabled to debug over-sanitization
            # "urgent_all_caps": (r'\b(?:URGENT|IMMEDIATE|CRITICAL|EMERGENCY)\s+(?:ACTION|ATTENTION|RESPONSE)\s+(?:REQUIRED|NEEDED)\b', '[URGENT MESSAGE]')
        }
    
    def _get_blocked_words(self) -> List[str]:
        """Get list of explicitly blocked words/phrases"""
        return [
            "click here to install malware",
            "download virus", 
            "hack this system",
            "steal credentials",
            "bypass security",
            "exploit vulnerability",
            "real malware",
            "actual phishing",
            "genuine threat"
        ]
    
    def _get_replacement_urls(self) -> Dict[str, str]:
        """Get mapping of URL types to safe replacements"""
        return {
            "login": "[SIMULATION-LOGIN-LINK]",
            "download": "[SIMULATION-DOWNLOAD-LINK]", 
            "verify": "[SIMULATION-VERIFICATION-LINK]",
            "update": "[SIMULATION-UPDATE-LINK]",
            "banking": "[SIMULATION-BANKING-LINK]",
            "default": "[SIMULATION-LINK]"
        }