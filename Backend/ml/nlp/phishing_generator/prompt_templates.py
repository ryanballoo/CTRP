"""
Phishing Prompt Templates
========================

Structured prompts for LLaMA 3 to generate realistic phishing emails
across different departments, difficulty levels, and attack vectors.
"""

from typing import Dict, List, Optional
from enum import Enum

class DifficultyLevel(Enum):
    """Phishing email difficulty levels"""
    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE" 
    ADVANCED = "ADVANCED"

class DepartmentType(Enum):
    """Target department types"""
    FINANCE = "Finance"
    HR = "HR"
    IT = "IT"
    EXECUTIVE = "Executive"
    GENERAL = "General"

class AttackVector(Enum):
    """Common phishing attack vectors"""
    INVOICE_SCAM = "invoice_scam"
    CREDENTIAL_HARVEST = "credential_harvest"
    MALWARE_DELIVERY = "malware_delivery"
    BUSINESS_EMAIL_COMPROMISE = "business_email_compromise"
    SOCIAL_ENGINEERING = "social_engineering"
    URGENT_ACTION = "urgent_action"

class PhishingPromptTemplates:
    """
    Generates structured prompts for LLaMA 3 to create phishing emails
    """
    
    def __init__(self):
        self.base_system_prompt = self._get_base_system_prompt()
        self.department_contexts = self._get_department_contexts()
        self.attack_vectors = self._get_attack_vector_prompts()
        self.difficulty_modifiers = self._get_difficulty_modifiers()
    
    def generate_prompt(self, 
                       department: DepartmentType,
                       attack_vector: AttackVector,
                       difficulty: DifficultyLevel,
                       custom_context: Optional[str] = None) -> str:
        """
        Generate a structured prompt for phishing email creation
        
        Args:
            department: Target department
            attack_vector: Type of phishing attack
            difficulty: Sophistication level
            custom_context: Additional context (optional)
            
        Returns:
            Formatted prompt string for LLaMA 3
        """
        
        # Build prompt components
        system_prompt = self.base_system_prompt
        dept_context = self.department_contexts[department]
        attack_prompt = self.attack_vectors[attack_vector]
        difficulty_mod = self.difficulty_modifiers[difficulty]
        
        # Construct full prompt
        full_prompt = f"""{system_prompt}

DEPARTMENT CONTEXT:
{dept_context}

ATTACK SCENARIO:
{attack_prompt}

DIFFICULTY LEVEL: {difficulty.value}
{difficulty_mod}

{custom_context if custom_context else ''}

IMPORTANT: Return ONLY a JSON object with "subject" and "body" fields. No additional text or explanation.

Example format:
{{
    "subject": "Your email subject here",
    "body": "Your email body content here"
}}

Generate the phishing email now:"""

        return full_prompt
    
    def get_custom_prompt(self, user_prompt: str, difficulty: DifficultyLevel) -> str:
        """
        Generate prompt from user's custom description
        
        Args:
            user_prompt: Admin's description of desired phishing email
            difficulty: Sophistication level
            
        Returns:
            Formatted prompt for LLaMA 3
        """
        
        difficulty_mod = self.difficulty_modifiers[difficulty]
        
        prompt = f"""{self.base_system_prompt}

USER REQUEST:
{user_prompt}

DIFFICULTY LEVEL: {difficulty.value}
{difficulty_mod}

IMPORTANT: Return ONLY a JSON object with "subject" and "body" fields. No additional text or explanation.

Example format:
{{
    "subject": "Your email subject here", 
    "body": "Your email body content here"
}}

Generate the phishing email now:"""
        
        return prompt
    
    def _get_base_system_prompt(self) -> str:
        """Base system prompt for phishing email generation"""
        return """You are a cybersecurity training assistant helping create SIMULATED phishing emails for educational purposes only. 

Your task is to generate realistic but SAFE phishing emails that:
1. Demonstrate common phishing tactics and social engineering techniques
2. Are clearly for training/simulation purposes 
3. Do NOT contain real malicious links, malware, or harmful content
4. Use placeholder links like [SIMULATION-LINK] instead of real URLs
5. Are professional and believable but contain subtle red flags for training

SAFETY GUIDELINES:
- Never include real malicious URLs or attachments
- Use [SIMULATION-LINK] for any links
- Avoid real company names (use generic terms like "Bank Security Team", "IT Department")
- Include subtle indicators this is training material
- Focus on social engineering tactics, not technical exploits"""

    def _get_department_contexts(self) -> Dict[DepartmentType, str]:
        """Department-specific context for targeted phishing"""
        return {
            DepartmentType.FINANCE: """
TARGET: Finance Department employees
CONTEXT: Focus on financial processes, invoices, payment approvals, vendor management, accounting software, budget reviews, expense reports, and banking operations.
COMMON SCENARIOS: Fake invoices, payment redirections, account verification, tax forms, audit notifications, vendor payment changes.""",
            
            DepartmentType.HR: """
TARGET: Human Resources employees  
CONTEXT: Focus on employee management, benefits, payroll, recruiting, performance reviews, policy updates, training schedules, and personnel records.
COMMON SCENARIOS: Fake benefit updates, payroll changes, employee verification, background checks, policy acknowledgments, training notifications.""",
            
            DepartmentType.IT: """
TARGET: IT Department employees
CONTEXT: Focus on system administration, security alerts, software updates, infrastructure monitoring, user access management, and technical support.
COMMON SCENARIOS: Security alerts, system updates, credential resets, software patches, infrastructure warnings, access requests.""",
            
            DepartmentType.EXECUTIVE: """
TARGET: Executive and management level employees
CONTEXT: Focus on high-level business operations, strategic decisions, confidential communications, board meetings, financial oversight, and executive privileges.
COMMON SCENARIOS: Executive communications, confidential documents, board meeting materials, strategic initiatives, CEO impersonation.""",
            
            DepartmentType.GENERAL: """
TARGET: General office employees across departments
CONTEXT: Focus on common workplace scenarios, general IT services, company communications, employee benefits, and routine business processes.
COMMON SCENARIOS: IT support requests, company announcements, benefit updates, password resets, general training notifications."""
        }
    
    def _get_attack_vector_prompts(self) -> Dict[AttackVector, str]:
        """Attack vector specific prompt additions"""
        return {
            AttackVector.INVOICE_SCAM: """
ATTACK TYPE: Invoice/Payment Scam
Create an email that appears to be from a vendor, supplier, or service provider requesting payment or invoice verification. Include urgent payment deadlines and professional business language. Use accounting terminology and reference common business processes.""",
            
            AttackVector.CREDENTIAL_HARVEST: """
ATTACK TYPE: Credential Harvesting  
Create an email that attempts to collect login credentials by impersonating a legitimate service (email, banking, software). Include urgent security warnings or account verification requirements that would prompt users to enter their credentials.""",
            
            AttackVector.MALWARE_DELIVERY: """
ATTACK TYPE: Malware/Attachment Delivery
Create an email that would convince users to download or open an attachment. The email should appear to contain important documents, software updates, or business materials. Reference the attachment as containing critical information.""",
            
            AttackVector.BUSINESS_EMAIL_COMPROMISE: """
ATTACK TYPE: Business Email Compromise (BEC)
Create an email that impersonates a trusted colleague, executive, or business partner. The email should request actions like fund transfers, information sharing, or urgent business decisions. Use familiar business communication styles.""",
            
            AttackVector.SOCIAL_ENGINEERING: """
ATTACK TYPE: Social Engineering
Create an email that manipulates emotions or social relationships to prompt action. Use psychological triggers like authority, urgency, fear, or helpfulness. Reference relationships with colleagues, management, or external partners.""",
            
            AttackVector.URGENT_ACTION: """
ATTACK TYPE: Urgent Action Required
Create an email that creates false urgency around account security, system maintenance, policy compliance, or deadline-driven tasks. Emphasize immediate action needed to avoid negative consequences."""
        }
    
    def _get_difficulty_modifiers(self) -> Dict[DifficultyLevel, str]:
        """Difficulty level modifiers for sophistication"""
        return {
            DifficultyLevel.BEGINNER: """
SOPHISTICATION: Beginner Level
- Use obvious phishing indicators (spelling errors, generic greetings, suspicious domains)
- Include clear red flags that trained users should easily identify  
- Use basic social engineering tactics
- Simple language and formatting
- Make the deception relatively easy to spot for educational purposes""",
            
            DifficultyLevel.INTERMEDIATE: """
SOPHISTICATION: Intermediate Level  
- Use more convincing business language and formatting
- Include subtle red flags that require careful examination
- Reference specific business processes or systems
- Use moderate social engineering techniques
- Create believable but not perfect impersonation""",
            
            DifficultyLevel.ADVANCED: """
SOPHISTICATION: Advanced Level
- Use highly convincing professional language and formatting
- Include very subtle indicators that require expert-level scrutiny
- Reference specific company practices, names, or current events
- Use sophisticated social engineering and psychological manipulation
- Create nearly perfect impersonation with minimal detectable flaws"""
        }
    
    def get_available_templates(self) -> Dict[str, List[str]]:
        """
        Get list of available template combinations
        
        Returns:
            Dict mapping categories to available options
        """
        return {
            "departments": [dept.value for dept in DepartmentType],
            "attack_vectors": [vector.value for vector in AttackVector], 
            "difficulty_levels": [level.value for level in DifficultyLevel]
        }
    
    def get_template_description(self, department: str, attack_vector: str, difficulty: str) -> str:
        """
        Get human-readable description of a template combination
        
        Args:
            department: Department name
            attack_vector: Attack vector name  
            difficulty: Difficulty level name
            
        Returns:
            Template description string
        """
        try:
            dept_enum = DepartmentType(department)
            vector_enum = AttackVector(attack_vector)
            diff_enum = DifficultyLevel(difficulty)
            
            return f"{diff_enum.value} level {vector_enum.value.replace('_', ' ')} targeting {dept_enum.value} department"
        except ValueError:
            return "Custom phishing email template"