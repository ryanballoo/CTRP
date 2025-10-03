"""
Survey Risk Scoring Module
==========================

Rule-based risk scoring for admin signup survey responses.
This module calculates initial organizational risk scores based on survey data
collected during the admin signup process.

Risk Factors:
- Industry type (higher risk for finance, healthcare, government)
- Company size (larger companies have more complex attack surfaces)
- Security team presence (dedicated teams reduce risk)  
- Training frequency (regular training reduces risk)
- Security tools usage (comprehensive tools reduce risk)
- Recent incidents (recent breaches increase risk)
- MFA usage (multi-factor authentication reduces risk)
"""

from typing import Dict, List, Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class RiskLevel(Enum):
    """Risk level classifications"""
    LOW = "LOW"
    MEDIUM = "MEDIUM" 
    HIGH = "HIGH"

# Industry risk classifications - using dict for better structure
INDUSTRY_RISK_MAPPING = {
    "HIGH": {
        "industries": [
            "Financial Services", "Banking", "Finance", "Insurance", 
            "Healthcare", "Government", "Defense", "Critical Infrastructure",
            "Energy", "Utilities", "Telecommunications"
        ],
        "adjustment": 12,  # Normalized weight
        "description": "High-value targets with strict compliance requirements"
    },
    "MEDIUM": {
        "industries": [
            "Technology", "Software", "E-commerce", "Retail",
            "Manufacturing", "Transportation", "Legal Services",
            "Consulting", "Media", "Entertainment"
        ],
        "adjustment": 5,   # Normalized weight
        "description": "Moderate risk with valuable digital assets"
    },
    "LOW": {
        "industries": [
            "Education", "Non-profit", "Agriculture", "Construction",
            "Real Estate", "Hospitality", "Food Service", "Other"
        ],
        "adjustment": -3,  # Normalized weight
        "description": "Lower risk profile with fewer digital assets"
    }
}

# Scaling factors for transparent, data-driven risk assessment
SCALING_FACTORS = {
    'company_size': {
        'large': 1.0,      # 1000+ employees
        'medium': 0.5,     # 100-999 employees  
        'small': 0.0,      # 10-99 employees
        'micro': -0.4      # <10 employees
    },
    'security_team': {
        'yes': -1.0,       # Full dedicated team
        'outsourced': -0.5, # Outsourced security
        'no': 0.8          # No security team
    },
    'training': {
        'monthly': -1.0,     # Monthly/quarterly training
        'semi_annual': -0.5, # Semi-annual training
        'annual': 0.25,      # Annual training only
        'never': 1.0         # No training program
    },
    'security_tools': {
        'excellent': -1.0,   # 5+ categories covered
        'good': -0.5,        # 3-4 categories covered
        'basic': 0.2,        # 1-2 categories covered
        'none': 0.6          # No tools or coverage
    },
    'incidents': {
        'yes': 1.0,          # Recent incidents
        'no': -0.25          # No recent incidents
    },
    'mfa': {
        'yes': -1.0,         # MFA implemented
        'no': 0.7            # No MFA
    }
}

class SurveyRiskScorer:
    """Rule-based risk scoring for survey responses with balanced weighting"""
    
    def __init__(self):
        self.base_score = 50.0  # Start with medium risk baseline
        self.max_score = 100.0
        self.min_score = 10.0   # Minimum floor to prevent unrealistically low scores
        
        # Normalized weight system - all factors have similar impact ranges
        self.weights = {
            'industry': 12,        # High-risk industries get significant penalty
            'company_size': 8,     # Larger companies have more attack surface  
            'security_team': 10,   # Dedicated security is crucial
            'training': 8,         # Regular training reduces risk
            'security_tools': 10,  # Comprehensive tools are important
            'incidents': 12,       # Recent incidents are major red flags
            'mfa': 10             # MFA is critical security control
        }
        
    def calculate_risk_score(self, survey_data: Dict) -> Dict:
        """
        Calculate organizational risk score based on survey responses
        
        Args:
            survey_data (Dict): Survey response data containing:
                - organizationName: str
                - industryType: str  
                - numEmployees: int
                - location: str
                - trainingFrequency: str
                - dedicatedSecurityTeam: str (Yes|No|Outsourced)
                - securityTools: List[str]
                - incidentLast12Months: str (Yes|No)
                - mfaUsage: str (Yes|No) - optional
                
        Returns:
            Dict: {
                'risk_score': float (0-100),
                'risk_level': str (LOW|MEDIUM|HIGH),
                'risk_factors': List[str],
                'risk_breakdown': Dict[str, float],
                'recommendations': List[str]
            }
        """
        try:
            score = self.base_score
            risk_factors = []
            risk_breakdown = {}
            recommendations = []
            
            # 1. Industry Risk Assessment (normalized weight)
            industry_adjustment, industry_factor = self._assess_industry_risk(
                survey_data.get('industryType', '')
            )
            score += industry_adjustment
            risk_breakdown['industry'] = industry_adjustment
            if industry_factor:
                risk_factors.append(industry_factor)
            
            # 2. Company Size Risk (normalized weight)
            size_adjustment, size_factor = self._assess_size_risk(
                survey_data.get('numEmployees', 0)
            )
            score += size_adjustment
            risk_breakdown['company_size'] = size_adjustment
            if size_factor:
                risk_factors.append(size_factor)
            
            # 3. Security Team Presence (normalized weight)
            team_adjustment, team_factor, team_rec = self._assess_security_team(
                survey_data.get('dedicatedSecurityTeam', 'No')
            )
            score += team_adjustment
            risk_breakdown['security_team'] = team_adjustment
            if team_factor:
                risk_factors.append(team_factor)
            if team_rec:
                recommendations.append(team_rec)
            
            # 4. Training Frequency (normalized weight)
            training_adjustment, training_factor, training_rec = self._assess_training_frequency(
                survey_data.get('trainingFrequency', '')
            )
            score += training_adjustment
            risk_breakdown['training'] = training_adjustment
            if training_factor:
                risk_factors.append(training_factor)
            if training_rec:
                recommendations.append(training_rec)
            
            # 5. Security Tools Coverage (normalized weight)
            tools_adjustment, tools_factor, tools_rec = self._assess_security_tools(
                survey_data.get('securityTools', [])
            )
            score += tools_adjustment
            risk_breakdown['security_tools'] = tools_adjustment
            if tools_factor:
                risk_factors.append(tools_factor)
            if tools_rec:
                recommendations.append(tools_rec)
            
            # 6. Recent Security Incidents (normalized weight)
            incident_adjustment, incident_factor, incident_rec = self._assess_recent_incidents(
                survey_data.get('incidentLast12Months', 'No')
            )
            score += incident_adjustment
            risk_breakdown['recent_incidents'] = incident_adjustment
            if incident_factor:
                risk_factors.append(incident_factor)
            if incident_rec:
                recommendations.append(incident_rec)
            
            # 7. MFA Usage (normalized weight) - treat missing as 'No' (risk penalty)
            mfa_value = survey_data.get('mfaUsage', 'No')  # Default to 'No' if missing
            mfa_adjustment, mfa_factor, mfa_rec = self._assess_mfa_usage(mfa_value)
            score += mfa_adjustment
            risk_breakdown['mfa'] = mfa_adjustment
            if mfa_factor:
                risk_factors.append(mfa_factor)
            if mfa_rec:
                recommendations.append(mfa_rec)
            
            # Normalize score to 0-100 range
            final_score = max(self.min_score, min(self.max_score, score))
            
            # Determine risk level
            risk_level = self._determine_risk_level(final_score)
            
            # Add general recommendations based on risk level
            recommendations.extend(self._get_general_recommendations(risk_level))
            
            # Deduplicate recommendations to avoid repetition
            unique_recommendations = list(dict.fromkeys(recommendations))  # Preserves order while removing duplicates
            logger.debug(f"Recommendations after deduplication: {len(unique_recommendations)} (was {len(recommendations)})")
            
            result = {
                'risk_score': round(final_score, 1),
                'risk_level': risk_level.value,
                'risk_factors': risk_factors,
                'risk_breakdown': risk_breakdown,
                'recommendations': unique_recommendations,
                'organization_name': survey_data.get('organizationName', 'Unknown'),
                'assessment_date': self._get_current_timestamp()
            }
            
            # Debug logging for transparency during testing
            logger.debug(f"Risk breakdown details: {risk_breakdown}")
            logger.debug(f"Final score calculation: base={self.base_score}, final={final_score:.1f}, floor={self.min_score}")
            
            logger.info(f"Survey risk assessment completed for {survey_data.get('organizationName')}: {final_score:.1f} ({risk_level.value})")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating survey risk score: {e}")
            # Return safe default in case of error
            return {
                'risk_score': 50.0,
                'risk_level': RiskLevel.MEDIUM.value,
                'risk_factors': ['Assessment error - using default medium risk'],
                'risk_breakdown': {'error': 0},
                'recommendations': ['Complete security assessment recommended'],
                'organization_name': survey_data.get('organizationName', 'Unknown'),
                'assessment_date': self._get_current_timestamp()
            }
    
    def _assess_industry_risk(self, industry: str) -> tuple[float, Optional[str]]:
        """Assess risk based on industry type with comprehensive labeling"""
        logger.debug(f"Assessing industry risk for: {industry}")
        
        # Check each risk category and provide descriptive labels for all levels
        for risk_level, risk_data in INDUSTRY_RISK_MAPPING.items():
            if industry in risk_data["industries"]:
                adjustment = risk_data["adjustment"]
                # Provide descriptive factor for all risk levels, not just high risk
                factor = f"{risk_level.lower()} risk industry: {industry}"
                logger.debug(f"Industry {industry} classified as {risk_level} risk (adjustment: {adjustment})")
                return float(adjustment), factor
        
        # Unknown industry - treat as medium risk
        logger.debug(f"Unknown industry type: {industry}, treating as medium risk")
        return 0.0, f"unknown industry type: {industry}"
    
    def _assess_size_risk(self, num_employees: int) -> tuple[float, Optional[str]]:
        """Assess risk based on company size using data-driven scaling factors"""
        logger.debug(f"Assessing size risk for {num_employees} employees")
        
        base_weight = self.weights['company_size']
        
        if num_employees >= 1000:
            scale = SCALING_FACTORS['company_size']['large']
            factor = "Large organization - complex attack surface"
        elif num_employees >= 100:
            scale = SCALING_FACTORS['company_size']['medium'] 
            factor = "Medium organization - moderate complexity"
        elif num_employees >= 10:
            scale = SCALING_FACTORS['company_size']['small']
            factor = None  # Neutral for small companies
        else:
            scale = SCALING_FACTORS['company_size']['micro']
            factor = None  # Small size advantage
            
        adjustment = base_weight * scale
        logger.debug(f"Company size adjustment: {adjustment} (base: {base_weight}, scale: {scale})")
        return adjustment, factor
    
    def _assess_security_team(self, team_status: str) -> tuple[float, Optional[str], Optional[str]]:
        """Assess risk based on security team using data-driven scaling factors"""
        logger.debug(f"Assessing security team status: {team_status}")
        
        team_status_clean = team_status.lower()
        base_weight = self.weights['security_team']
        
        if team_status_clean == 'yes':
            scale = SCALING_FACTORS['security_team']['yes']
            factor = None
            recommendation = None
        elif team_status_clean == 'outsourced':
            scale = SCALING_FACTORS['security_team']['outsourced']
            factor = None
            recommendation = None
        else:  # 'no' or other
            scale = SCALING_FACTORS['security_team']['no']
            factor = "No dedicated security team"
            recommendation = "Consider establishing or outsourcing security team"
            
        adjustment = base_weight * scale
        logger.debug(f"Security team adjustment: {adjustment} (base: {base_weight}, scale: {scale})")
        return adjustment, factor, recommendation
    
    def _assess_training_frequency(self, frequency: str) -> tuple[float, Optional[str], Optional[str]]:
        """Assess risk based on training frequency using data-driven scaling factors"""
        logger.debug(f"Assessing training frequency: {frequency}")
        
        frequency_clean = frequency.lower()
        base_weight = self.weights['training']
        
        if 'monthly' in frequency_clean or 'quarterly' in frequency_clean:
            scale = SCALING_FACTORS['training']['monthly']
            factor = None
            recommendation = None
        elif 'semi-annual' in frequency_clean or 'twice' in frequency_clean:
            scale = SCALING_FACTORS['training']['semi_annual']
            factor = None
            recommendation = None
        elif 'annual' in frequency_clean or 'yearly' in frequency_clean:
            scale = SCALING_FACTORS['training']['annual']
            factor = None
            recommendation = None
        elif 'never' in frequency_clean or 'none' in frequency_clean:
            scale = SCALING_FACTORS['training']['never']
            factor = "No security training program"
            recommendation = "Implement regular security awareness training"
        else:
            scale = SCALING_FACTORS['training']['semi_annual']  # Default to semi-annual for unclear
            factor = "Infrequent or unclear training schedule"
            recommendation = "Establish regular training program"
            
        adjustment = base_weight * scale
        logger.debug(f"Training frequency adjustment: {adjustment} (base: {base_weight}, scale: {scale})")
        return adjustment, factor, recommendation
    
    def _assess_security_tools(self, tools: List[str]) -> tuple[float, Optional[str], Optional[str]]:
        """Assess risk based on security tools using data-driven scaling factors"""
        logger.debug(f"Assessing security tools: {tools}")
        
        base_weight = self.weights['security_tools']
        
        if not tools:
            scale = SCALING_FACTORS['security_tools']['none']
            factor = "No security tools reported"
            recommendation = "Implement comprehensive security toolset"
        else:
            # Count coverage of key security areas with more efficient checking
            essential_categories = {
                'antivirus': ['antivirus', 'endpoint protection', 'malware'],
                'firewall': ['firewall', 'network security'],
                'backup': ['backup', 'disaster recovery'],
                'monitoring': ['siem', 'monitoring', 'logging', 'ids', 'ips'],
                'email_security': ['email security', 'spam filter'],
                'access_control': ['access control', 'identity management', 'iam']
            }
            
            covered_categories = self._count_tool_coverage(tools, essential_categories)
            
            # Score based on coverage using scaling factors
            if covered_categories >= 5:
                scale = SCALING_FACTORS['security_tools']['excellent']
                factor = None
                recommendation = None
            elif covered_categories >= 3:
                scale = SCALING_FACTORS['security_tools']['good']
                factor = None
                recommendation = None
            elif covered_categories >= 1:
                scale = SCALING_FACTORS['security_tools']['basic']
                factor = None
                recommendation = "Consider expanding security tool coverage"
            else:
                scale = SCALING_FACTORS['security_tools']['none']
                factor = "Limited security tool coverage"
                recommendation = "Implement comprehensive security tools"
        
        adjustment = base_weight * scale
        logger.debug(f"Security tools adjustment: {adjustment} (base: {base_weight}, scale: {scale}, coverage: {covered_categories if tools else 0})")
        return adjustment, factor, recommendation
    
    def _count_tool_coverage(self, tools: List[str], categories: Dict[str, List[str]]) -> int:
        """Helper method to efficiently count security tool coverage"""
        tools_lower = [tool.lower() for tool in tools]
        covered_categories = 0
        
        for category, keywords in categories.items():
            # More efficient: check if any keyword matches any tool
            if self._has_keyword_match(tools_lower, keywords):
                covered_categories += 1
        
        return covered_categories
    
    def _has_keyword_match(self, tools_lower: List[str], keywords: List[str]) -> bool:
        """Helper method to check if any keyword matches any tool"""
        for tool in tools_lower:
            for keyword in keywords:
                if keyword in tool:
                    return True
        return False
    
    def _assess_recent_incidents(self, incident_status: str) -> tuple[float, Optional[str], Optional[str]]:
        """Assess risk based on recent security incidents using scaling factors"""
        logger.debug(f"Assessing recent incidents: {incident_status}")
        
        base_weight = self.weights['incidents']
        incident_clean = incident_status.lower()
        
        if incident_clean == 'yes':
            scale = SCALING_FACTORS['incidents']['yes']
            factor = "Recent security incidents reported"
            recommendation = "Review incident response and prevention measures"
        else:
            scale = SCALING_FACTORS['incidents']['no']
            factor = None
            recommendation = None
        
        adjustment = base_weight * scale
        logger.debug(f"Incidents adjustment: {adjustment} (base: {base_weight}, scale: {scale})")
        return adjustment, factor, recommendation
    
    def _assess_mfa_usage(self, mfa_status: str) -> tuple[float, Optional[str], Optional[str]]:
        """Assess risk based on MFA usage using scaling factors"""
        logger.debug(f"Assessing MFA usage: {mfa_status}")
        
        base_weight = self.weights['mfa']
        mfa_clean = mfa_status.lower()
        
        if mfa_clean == 'yes':
            scale = SCALING_FACTORS['mfa']['yes']
            factor = None
            recommendation = None
        else:
            scale = SCALING_FACTORS['mfa']['no']
            factor = "Multi-factor authentication not in use"
            recommendation = "Implement MFA for critical systems"
        
        adjustment = base_weight * scale
        logger.debug(f"MFA adjustment: {adjustment} (base: {base_weight}, scale: {scale})")
        return adjustment, factor, recommendation
    
    def _determine_risk_level(self, score: float) -> RiskLevel:
        """Determine risk level based on final score"""
        if score >= 70:
            return RiskLevel.HIGH
        elif score <= 30:
            return RiskLevel.LOW
        else:
            return RiskLevel.MEDIUM
    
    def _get_general_recommendations(self, risk_level: RiskLevel) -> List[str]:
        """Get general recommendations based on risk level"""
        if risk_level == RiskLevel.HIGH:
            return [
                "Conduct comprehensive security audit",
                "Implement security awareness training program",
                "Consider cybersecurity insurance",
                "Develop incident response plan"
            ]
        elif risk_level == RiskLevel.MEDIUM:
            return [
                "Regular security assessments recommended",
                "Monitor security tool effectiveness",
                "Update security policies regularly"
            ]
        else:  # LOW
            return [
                "Maintain current security practices",
                "Stay informed on emerging threats",
                "Annual security review recommended"
            ]
    
    def _get_current_timestamp(self) -> str:
        """Get current timestamp for assessment"""
        from datetime import datetime
        return datetime.now().isoformat()

# Global instance for easy import
survey_risk_scorer = SurveyRiskScorer()