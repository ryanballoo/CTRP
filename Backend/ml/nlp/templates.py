"""
Email Templates
==============

Predefined templates and prompt structures for simulation generation
"""

from typing import Dict, List
from datetime import datetime

class SimulationTemplates:
    """Predefined simulation email templates"""
    
    def __init__(self):
        self.base_templates = self._load_base_templates()
        self.prompt_templates = self._load_prompt_templates()
    
    def _load_base_templates(self) -> Dict:
        """Load base email templates by department and difficulty"""
        
        return {
            'Finance': {
                'BEGINNER': [
                    {
                        'subject': 'Urgent: Invoce Payment Required',
                        'body': '''Dear Finance Team,

We need you to process payment for the attached invoce immediately. There are penalties if not paid today.

Click here to pay: [SIMULATION-LINK]

Thank you,
Accounts Team'''
                    },
                    {
                        'subject': 'URGENT: Bank Account Verification Needed!!!',
                        'body': '''Hello,

Your bank account needs verification or it will be closed. Please verify now by clicking the link below.

VERIFY NOW: [SIMULATION-LINK]

Bank Security Team'''
                    }
                ],
                'INTERMEDIATE': [
                    {
                        'subject': 'Invoice Approval Required - Vendor Payment',
                        'body': '''Dear Finance Department,

We have received an invoice from ABC Supplies that requires your approval. The amount is $15,847.32 and needs to be processed by end of business today.

Please review and approve: [SIMULATION-LINK]

Best regards,
Accounts Payable'''
                    }
                ],
                'ADVANCED': [
                    {
                        'subject': 'Quarterly Financial Review - Action Required',
                        'body': '''Dear Finance Team,

As part of our quarterly financial review process, we need your department to verify the attached financial statements and approve the reconciliation report.

The external auditors have requested this information by COB today to maintain our compliance schedule. Please access the secure review portal using the link below:

[SIMULATION-LINK]

If you have any questions, please contact the Finance Operations team.

Best regards,
Sarah Johnson
Senior Financial Analyst'''
                    }
                ]
            },
            'HR': {
                'BEGINNER': [
                    {
                        'subject': 'Employee Benefits Update - Action Needed',
                        'body': '''Hi HR Team,

All employee benefits need to be updated in the system. Please login and update everyone's information.

Login here: [SIMULATION-LINK]

HR Admin'''
                    }
                ],
                'INTERMEDIATE': [
                    {
                        'subject': 'Mandatory Training Compliance Update',
                        'body': '''Dear HR Department,

We need to update our training compliance records for the upcoming audit. Please review the attached employee training status report and update any missing certifications.

Access the compliance portal: [SIMULATION-LINK]

This needs to be completed by Friday.

Best regards,
Compliance Team'''
                    }
                ],
                'ADVANCED': [
                    {
                        'subject': 'Employee Data Protection Compliance Review',
                        'body': '''Dear HR Team,

Following the recent updates to data protection regulations, we need to conduct a comprehensive review of our employee data handling procedures.

Please access the secure compliance portal to review and update our current policies. This review is required to maintain our certification and must be completed within the next 48 hours.

Secure Access Portal: [SIMULATION-LINK]

For any questions regarding this compliance review, please contact the Legal Department.

Best regards,
Michael Chen
Data Protection Officer'''
                    }
                ]
            },
            'IT': {
                'BEGINNER': [
                    {
                        'subject': 'System Update Required - Click Now',
                        'body': '''IT Team,

Your system needs an urgent security update. Click the link to install now or your access will be blocked.

Update now: [SIMULATION-LINK]

IT Security'''
                    }
                ],
                'INTERMEDIATE': [
                    {
                        'subject': 'Security Patch Deployment - Action Required',
                        'body': '''Dear IT Department,

A critical security patch has been released for our network infrastructure. Please review the patch notes and schedule deployment during the next maintenance window.

Access patch management system: [SIMULATION-LINK]

The patch addresses several high-priority vulnerabilities and should be deployed within 72 hours.

IT Security Team'''
                    }
                ],
                'ADVANCED': [
                    {
                        'subject': 'Infrastructure Monitoring Alert - Immediate Review Required',
                        'body': '''Dear IT Operations Team,

Our monitoring systems have detected unusual network activity patterns that require immediate investigation. The anomaly detection algorithms have flagged several connections that fall outside normal operational parameters.

Please access the security dashboard to review the detailed analysis and determine if any remediation actions are necessary:

[SIMULATION-LINK]

This alert was generated automatically by our SIEM system and requires acknowledgment within 2 hours per our incident response procedures.

Best regards,
Network Operations Center
Automated Monitoring System'''
                    }
                ]
            }
        }
    
    def _load_prompt_templates(self) -> Dict:
        """Load prompt templates for AI generation"""
        
        return {
            'base_prompt': '''Generate a phishing simulation email for cybersecurity training purposes.

Department: {department}
Risk Level: {risk_level}
Difficulty: {difficulty}
Tone: {tone}
Goal: {goal}

Requirements:
- Create realistic but safe training content
- Include subject line and email body
- Add appropriate call-to-action
- Use professional language appropriate for {department}
- Keep content under 200 words
- No real company names or harmful links

Email:''',
            
            'department_specific': {
                'Finance': '''Focus on financial processes, invoices, payments, audits, and compliance.
Common scenarios: vendor payments, financial reports, tax deadlines, audit requests.''',
                
                'HR': '''Focus on employee management, benefits, policies, and compliance.
Common scenarios: policy updates, training requirements, benefit changes, employee records.''',
                
                'IT': '''Focus on system security, updates, maintenance, and technical issues.
Common scenarios: security patches, system maintenance, access issues, technical alerts.''',
                
                'Engineering': '''Focus on development processes, code reviews, project management.
Common scenarios: code repositories, project deadlines, technical documentation, client requirements.''',
                
                'Sales': '''Focus on client relationships, deals, proposals, and CRM activities.
Common scenarios: client meetings, proposal reviews, deal updates, lead information.''',
                
                'Marketing': '''Focus on campaigns, content, analytics, and brand management.
Common scenarios: campaign performance, content reviews, analytics reports, brand assets.'''
            },
            
            'difficulty_modifiers': {
                'BEGINNER': '''Make obvious red flags:
- Include spelling/grammar mistakes
- Use suspicious sender addresses
- Add excessive urgency language
- Make threats about account closure''',
                
                'INTERMEDIATE': '''Make moderately realistic:
- Professional appearance with subtle inconsistencies
- Plausible sender information
- Some urgency but not aggressive
- Mix convincing and questionable elements''',
                
                'ADVANCED': '''Make highly convincing:
- Perfect grammar and professional tone
- Realistic sender and company information
- Sophisticated social engineering
- Minimal obvious red flags'''
            }
        }
    
    def get_template(self, department: str, difficulty: str) -> Dict:
        """Get a random template for department and difficulty"""
        
        dept_templates = self.base_templates.get(department, {})
        difficulty_templates = dept_templates.get(difficulty, [])
        
        if difficulty_templates:
            import random
            return random.choice(difficulty_templates)
        
        # Fallback template
        return {
            'subject': 'Action Required',
            'body': f'''Dear {department} Team,

We need your immediate attention on an important matter that requires verification.

Please review and take action: [SIMULATION-LINK]

This must be completed within 24 hours.

Best regards,
System Administrator'''
        }
    
    def build_generation_prompt(self, 
                              department: str,
                              risk_level: str,
                              difficulty: str,
                              tone: str = "professional",
                              goal: str = "credential harvesting") -> str:
        """Build complete prompt for AI generation"""
        
        base = self.prompt_templates['base_prompt'].format(
            department=department,
            risk_level=risk_level,
            difficulty=difficulty,
            tone=tone,
            goal=goal
        )
        
        # Add department-specific context
        dept_context = self.prompt_templates['department_specific'].get(department, '')
        if dept_context:
            base += f"\n\nDepartment Context:\n{dept_context}"
        
        # Add difficulty modifier
        difficulty_mod = self.prompt_templates['difficulty_modifiers'].get(difficulty, '')
        if difficulty_mod:
            base += f"\n\nDifficulty Instructions:\n{difficulty_mod}"
        
        return base
    
    def get_subject_variations(self, base_subject: str, difficulty: str) -> List[str]:
        """Generate subject line variations"""
        
        variations = [base_subject]
        
        if difficulty == 'BEGINNER':
            # Add obvious red flags
            variations.extend([
                f"URGENT!!! {base_subject}",
                f"{base_subject} - ACT NOW OR LOSE ACCESS",
                base_subject.replace('Required', 'REQUIRED!!!'),
                base_subject + " (IMMEDIATE ACTION NEEDED)"
            ])
        
        elif difficulty == 'INTERMEDIATE':
            # Add moderate urgency
            variations.extend([
                f"[Action Required] {base_subject}",
                f"Time Sensitive: {base_subject}",
                f"{base_subject} - Response Needed",
                f"Important: {base_subject}"
            ])
        
        elif difficulty == 'ADVANCED':
            # Keep professional
            variations.extend([
                f"Re: {base_subject}",
                f"{base_subject} - Please Review",
                f"Follow-up: {base_subject}",
                f"{base_subject} - Your Input Needed"
            ])
        
        return variations

# Global template instance
simulation_templates = SimulationTemplates()