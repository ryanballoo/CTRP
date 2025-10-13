"""
Difficulty Scaler
================

Adjusts simulation difficulty based on user risk levels and department context
"""

import logging
from typing import Dict, List
from ..config.settings import MLSettings

logger = logging.getLogger(__name__)

class DifficultyScaler:
    """Scale simulation difficulty based on user/department risk"""
    
    def __init__(self):
        self.ml_settings = MLSettings()
        self.risk_thresholds = self.ml_settings.get_risk_thresholds()
    
    def adjust_prompt_for_difficulty(self, base_prompt: str, difficulty_level: str) -> str:
        """Adjust generation prompt based on difficulty"""
        
        adjustments = {
            "BEGINNER": """
Make the phishing attempt obvious with:
- Spelling mistakes and grammar errors
- Suspicious sender addresses
- Generic greetings
- Clear red flags for training purposes""",
            
            "INTERMEDIATE": """
Make it moderately realistic with:
- Professional appearance but subtle inconsistencies
- Plausible but not perfect sender information
- Some urgency but not overly aggressive
- Mix of convincing and questionable elements""",
            
            "ADVANCED": """
Make it highly convincing with:
- Perfect grammar and professional tone
- Realistic sender information and branding
- Sophisticated social engineering tactics
- Minimal obvious red flags"""
        }
        
        difficulty_upper = difficulty_level.upper()
        adjustment = adjustments.get(difficulty_upper, adjustments["INTERMEDIATE"])
        
        return f"{base_prompt}\n\nDifficulty Instructions:\n{adjustment}"
    
    def determine_difficulty_from_risk(self, risk_score: float) -> str:
        """Determine difficulty level based on user risk score"""
        
        thresholds = self.risk_thresholds
        
        if risk_score <= thresholds['LOW']:
            return "ADVANCED"  # Low risk users get harder simulations
        elif risk_score <= thresholds['MEDIUM']:
            return "INTERMEDIATE"
        else:
            return "BEGINNER"  # High risk users get easier simulations
    
    def get_department_context(self, department: str) -> Dict:
        """Get department-specific context for simulations"""
        
        contexts = {
            'Finance': {
                'common_targets': ['invoices', 'payments', 'financial reports'],
                'typical_senders': ['vendors', 'banks', 'accounting software'],
                'urgency_triggers': ['payment deadlines', 'audit requests', 'tax deadlines'],
                'risk_factors': ['financial data access', 'payment authorization']
            },
            'HR': {
                'common_targets': ['employee records', 'benefits', 'policies'],
                'typical_senders': ['management', 'benefits providers', 'training platforms'],
                'urgency_triggers': ['policy updates', 'benefit deadlines', 'compliance'],
                'risk_factors': ['personal data access', 'employee information']
            },
            'IT': {
                'common_targets': ['system access', 'security updates', 'maintenance'],
                'typical_senders': ['system admins', 'security teams', 'vendors'],
                'urgency_triggers': ['security patches', 'system outages', 'access issues'],
                'risk_factors': ['system privileges', 'infrastructure access']
            },
            'Engineering': {
                'common_targets': ['code repositories', 'project files', 'technical docs'],
                'typical_senders': ['project managers', 'clients', 'development tools'],
                'urgency_triggers': ['project deadlines', 'code reviews', 'client requests'],
                'risk_factors': ['intellectual property', 'source code access']
            },
            'Sales': {
                'common_targets': ['client data', 'proposals', 'contracts'],
                'typical_senders': ['prospects', 'clients', 'CRM systems'],
                'urgency_triggers': ['deal deadlines', 'client meetings', 'proposal reviews'],
                'risk_factors': ['client information', 'sales data']
            },
            'Marketing': {
                'common_targets': ['campaigns', 'analytics', 'content'],
                'typical_senders': ['agencies', 'platforms', 'analytics tools'],
                'urgency_triggers': ['campaign launches', 'content deadlines', 'performance reviews'],
                'risk_factors': ['brand assets', 'customer data']
            }
        }
        
        return contexts.get(department, {
            'common_targets': ['documents', 'systems', 'information'],
            'typical_senders': ['colleagues', 'management', 'external partners'],
            'urgency_triggers': ['deadlines', 'reviews', 'updates'],
            'risk_factors': ['data access', 'system privileges']
        })
    
    def adjust_tone_for_context(self, base_tone: str, department: str, risk_level: str) -> str:
        """Adjust email tone based on department and risk context"""
        
        tone_adjustments = {
            'Finance': {
                'HIGH': 'urgent_financial',
                'MEDIUM': 'professional_business',
                'LOW': 'formal_corporate'
            },
            'HR': {
                'HIGH': 'urgent_compliance',
                'MEDIUM': 'friendly_professional',
                'LOW': 'formal_policy'
            },
            'IT': {
                'HIGH': 'urgent_security',
                'MEDIUM': 'technical_professional',
                'LOW': 'formal_technical'
            }
        }
        
        dept_tones = tone_adjustments.get(department, {})
        return dept_tones.get(risk_level, base_tone)
    
    def get_simulation_parameters(self, user_data: Dict) -> Dict:
        """Get complete simulation parameters for a user"""
        
        risk_score = user_data.get('individual_risk', 0.5)
        department = user_data.get('department', 'General')
        
        difficulty = self.determine_difficulty_from_risk(risk_score)
        context = self.get_department_context(department)
        
        # Determine risk level category
        if risk_score <= self.risk_thresholds['LOW']:
            risk_level = 'LOW'
        elif risk_score <= self.risk_thresholds['MEDIUM']:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'HIGH'
        
        tone = self.adjust_tone_for_context('professional', department, risk_level)
        
        return {
            'difficulty': difficulty,
            'risk_level': risk_level,
            'department': department,
            'tone': tone,
            'context': context,
            'user_risk_score': risk_score
        }

# Global scaler instance
difficulty_scaler = DifficultyScaler()