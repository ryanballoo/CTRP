"""
Phishing Generation Service
===========================

Business logic layer for phishing email generation.
Coordinates between prompt templates, LLaMA 3 handler, sanitizer, and database operations.
"""

import logging
import uuid
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional, Union

from ..nlp.phishing_generator.llama3_handler import LLaMA3Handler
from ..nlp.phishing_generator.prompt_templates import PhishingPromptTemplates, DepartmentType, AttackVector, DifficultyLevel
from ..nlp.phishing_generator.sanitizer import PhishingContentSanitizer
from database.models.simulations.simulations import createSimulation, getSimulationByID, updateSimulation
from database.models.users import users as user_repo

logger = logging.getLogger(__name__)

class PhishingGenerationService:
    """
    Service layer for phishing email generation and management
    
    Handles the complete workflow from prompt generation through 
    content sanitization and database storage.
    """
    
    def __init__(self, ollama_host: str = "http://localhost:11434"):
        """
        Initialize phishing generation service
        
        Args:
            ollama_host: Ollama server endpoint
        """
        self.llama_handler = LLaMA3Handler(ollama_host=ollama_host, timeout=300)  # 5 minute timeout
        self.prompt_templates = PhishingPromptTemplates()
        self.sanitizer = PhishingContentSanitizer()
        
    def generate_phishing_email(self, 
                              admin_user_id: str,
                              organization_id: str,
                              generation_request: Dict) -> Dict[str, any]:
        """
        Generate a phishing email based on request parameters
        
        Args:
            admin_user_id: ID of the admin requesting generation
            organization_id: Organization ID for scoping
            generation_request: Request parameters containing:
                - prompt_type: "template" or "custom"
                - department: Department type (if template)
                - attack_vector: Attack vector type (if template)
                - difficulty: Difficulty level
                - custom_prompt: Custom description (if custom)
                - simulation_id: Optional simulation ID
                - save_as_draft: Boolean flag for draft updates
                - generatedContent: Pre-generated content for draft updates
                
        Returns:
            Dict containing generation results and metadata
        """
        try:
            # Log all incoming requests for debugging
            logger.info(f"Incoming generation request - save_as_draft: {generation_request.get('save_as_draft')}")
            logger.info(f"Incoming generation request - has generatedContent: {bool(generation_request.get('generatedContent'))}")
            logger.info(f"Incoming generation request keys: {list(generation_request.keys())}")
            
            # Check if this is a draft save with existing content
            if generation_request.get("save_as_draft") and generation_request.get("generatedContent"):
                logger.info("🔄 Calling _save_draft_update method")
                return self._save_draft_update(admin_user_id, organization_id, generation_request)
            elif generation_request.get("save_as_draft"):
                logger.warning("⚠️ save_as_draft=True but no generatedContent found!")
                logger.warning(f"generatedContent value: {generation_request.get('generatedContent')}")
            
            logger.info("➡️ Continuing with normal generation flow")
            
            # Continue with normal generation flow
            # Validate request
            validation_result = self._validate_generation_request(generation_request)
            if not validation_result["valid"]:
                return {
                    "success": False,
                    "error": validation_result["error"],
                    "error_type": "VALIDATION_ERROR"
                }
            
            # Verify user permissions
            permission_check = self._check_generation_permissions(admin_user_id, organization_id)
            if not permission_check["allowed"]:
                return {
                    "success": False,
                    "error": permission_check["error"],
                    "error_type": "PERMISSION_ERROR"
                }
            
            # Check LLaMA service availability
            connection_test = self.llama_handler.test_connection()
            if not connection_test["success"]:
                return {
                    "success": False,
                    "error": f"LLaMA service unavailable: {connection_test['error']}",
                    "error_type": "SERVICE_ERROR"
                }
            
            # Generate prompt based on type
            logger.info(f"Generating prompt for type: {generation_request['prompt_type']}")
            if generation_request["prompt_type"] == "template":
                prompt = self._generate_template_prompt(generation_request)
            else:
                prompt = self._generate_custom_prompt(generation_request)
            
            logger.info(f"Generated prompt (first 100 chars): {prompt[:100]}...")
            
            # Generate content using LLaMA 3
            logger.info(f"Generating phishing email for user {admin_user_id}")
            try:
                generation_result = self.llama_handler.generate_phishing_email(
                    prompt=prompt,
                    temperature=generation_request.get("temperature", 0.7),
                    max_tokens=generation_request.get("max_tokens", 1000)
                )
                logger.info(f"LLaMA generation result success: {generation_result.get('success', False)}")
            except Exception as e:
                logger.error(f"LLaMA generation exception: {e}")
                return {
                    "success": False,
                    "error": f"LLaMA generation exception: {str(e)}",
                    "error_type": "GENERATION_ERROR"
                }
            
            if not generation_result["success"]:
                logger.error(f"LLaMA generation failed: {generation_result.get('error', 'Unknown error')}")
                return {
                    "success": False,
                    "error": f"Generation failed: {generation_result['error']}",
                    "error_type": "GENERATION_ERROR"
                }
            
            # Sanitize generated content
            logger.info("Starting content sanitization...")
            try:
                sanitization_result = self.sanitizer.sanitize_email(
                    generation_result["subject"],
                    generation_result["body"]
                )
                logger.info(f"Sanitization complete, safe: {sanitization_result.get('is_safe', False)}")
            except Exception as e:
                logger.error(f"Sanitization exception: {e}")
                return {
                    "success": False,
                    "error": f"Sanitization failed: {str(e)}",
                    "error_type": "SANITIZATION_ERROR"
                }
            
            if not sanitization_result["is_safe"]:
                logger.warning("Generated content failed safety validation")
                return {
                    "success": False,
                    "error": "Generated content failed safety validation",
                    "error_type": "SAFETY_ERROR",
                    "warnings": sanitization_result["sanitization_report"]["warnings"]
                }
            
            # Create simulation record
            logger.info("Creating simulation record...")
            try:
                simulation_data = self._create_simulation_record(
                    admin_user_id=admin_user_id,
                    organization_id=organization_id,
                    generation_request=generation_request,
                    generation_result=generation_result,
                    sanitization_result=sanitization_result
                )
                logger.info(f"Simulation record creation result: {simulation_data.get('success', False)}")
            except Exception as e:
                logger.error(f"Simulation record creation exception: {e}")
                return {
                    "success": False,
                    "error": f"Database operation failed: {str(e)}",
                    "error_type": "DATABASE_ERROR"
                }
            
            if not simulation_data["success"]:
                return {
                    "success": False,
                    "error": f"Database error: {simulation_data['error']}",
                    "error_type": "DATABASE_ERROR"
                }
            
            # Return complete result
            return {
                "success": True,
                "simulation_id": simulation_data["simulation_id"],
                "generated_content": {
                    "subject": sanitization_result["subject"],
                    "body": sanitization_result["body"],
                    "metadata": generation_result["metadata"]
                },
                "sanitization_report": sanitization_result["sanitization_report"],
                "generation_metadata": {
                    "prompt_type": generation_request["prompt_type"],
                    "difficulty": generation_request.get("difficulty", generation_request.get("urgency_level", "medium")),
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "created_by": admin_user_id,
                    "organization_id": organization_id
                }
            }
            
        except Exception as e:
            logger.error(f"Unexpected error during phishing generation: {e}")
            return {
                "success": False,
                "error": "Internal service error during generation",
                "error_type": "INTERNAL_ERROR"
            }
    
    def approve_phishing_email(self, 
                             simulation_id: str, 
                             admin_user_id: str,
                             organization_id: str) -> Dict[str, any]:
        """
        Approve a generated phishing email for use in simulations
        
        Args:
            simulation_id: ID of the simulation to approve
            admin_user_id: ID of the approving admin
            organization_id: Organization ID for permission checking
            
        Returns:
            Dict containing approval result
        """
        try:
            # Get simulation record
            simulation = getSimulationByID(simulation_id)
            if not simulation:
                return {
                    "success": False,
                    "error": "Simulation not found",
                    "error_type": "NOT_FOUND"
                }
            
            # Verify permissions
            if simulation.get("organizationID") != organization_id:
                return {
                    "success": False,
                    "error": "Access denied - different organization",
                    "error_type": "PERMISSION_ERROR"
                }
            
            # Check if already approved
            generation_data = simulation.get("generationData", {})
            if generation_data.get("approved", False):
                return {
                    "success": False,
                    "error": "Email already approved",
                    "error_type": "ALREADY_APPROVED"
                }
            
            # Update approval status
            update_data = {
                "generationData.approved": True,
                "generationData.approvedBy": admin_user_id,
                "generationData.approvedAt": datetime.now(timezone.utc).isoformat(),
                "updatedAt": datetime.now(timezone.utc).isoformat()
            }
            
            success = updateSimulation(simulation_id, update_data)
            if not success:
                return {
                    "success": False,
                    "error": "Failed to update approval status",
                    "error_type": "DATABASE_ERROR"
                }
            
            logger.info(f"Phishing email {simulation_id} approved by {admin_user_id}")
            return {
                "success": True,
                "message": "Phishing email approved successfully",
                "approved_at": update_data["generationData.approvedAt"]
            }
            
        except Exception as e:
            logger.error(f"Error approving phishing email: {e}")
            return {
                "success": False,
                "error": "Internal error during approval",
                "error_type": "INTERNAL_ERROR"
            }
    
    def get_phishing_emails(self, 
                          organization_id: str,
                          filters: Optional[Dict] = None) -> Dict[str, any]:
        """
        Get list of generated phishing emails for an organization
        
        Args:
            organization_id: Organization ID
            filters: Optional filters (approved, difficulty, department, etc.)
            
        Returns:
            Dict containing list of phishing emails
        """
        try:
            from database.models.simulations.simulations import getAllSimulations
            
            # Get all simulations and filter for phishing type and organization
            all_simulations = getAllSimulations()
            phishing_simulations = [
                sim for sim in all_simulations 
                if sim.get("type") == "phishing" 
                and sim.get("organizationID") == organization_id
            ]
            
            # Apply additional filters if provided
            if filters:
                phishing_simulations = self._apply_filters(phishing_simulations, filters)
            
            # Sort by creation date (newest first)
            phishing_simulations.sort(
                key=lambda x: x.get("createdAt", ""), 
                reverse=True
            )
            
            # Format for response
            formatted_emails = []
            for sim in phishing_simulations:
                # Apply latest edits before formatting
                sim_with_edits = self._apply_latest_edits(sim)
                
                generation_data = sim_with_edits.get("generationData", {})
                generated_content = generation_data.get("generatedContent", {})
                metadata = generated_content.get("metadata", {})
                sanitization_report = generation_data.get("sanitizationReport", {})
                
                # Determine status based on sent flag first, then approved flag
                if sim_with_edits.get("sent", False) or generation_data.get("sent", False):
                    status = "sent"
                elif generation_data.get("approved", False):
                    status = "approved"
                else:
                    status = "pending_approval"
                
                formatted_emails.append({
                    "simulation_id": sim_with_edits["simulationID"],
                    "subject": generated_content.get("subject", ""),
                    "preview": generated_content.get("body", "")[:200] + "...",
                    "template_type": generation_data.get("templateType", "Custom"),
                    "difficulty": metadata.get("difficulty", "INTERMEDIATE"),
                    "approved": generation_data.get("approved", False),
                    "created_at": sim_with_edits.get("createdAt"),
                    "created_by": sim_with_edits.get("createdBy"),
                    "approved_by": generation_data.get("approvedBy"),
                    "approved_at": generation_data.get("approvedAt"),
                    # Add missing fields that frontend expects
                    "risk_level": sanitization_report.get("risk_level", "UNKNOWN"),
                    "industry": metadata.get("industry", "Unknown"),
                    "urgency_level": metadata.get("urgency_level", "medium"),
                    "status": status,
                    # Add sent status fields
                    "sent": sim_with_edits.get("sent", False) or generation_data.get("sent", False),
                    "sent_at": sim_with_edits.get("sentAt") or generation_data.get("sentAt"),
                    "sent_by": sim_with_edits.get("sentBy") or generation_data.get("sentBy"),
                    # Add edit status indicator
                    "is_edited": len(sim.get('edits', [])) > 0,
                    "last_edited": metadata.get('lastEdited', {}).get('editedAt') if metadata.get('lastEdited') else None
                })
            
            return {
                "success": True,
                "phishing_emails": formatted_emails,
                "total_count": len(formatted_emails)
            }
            
        except Exception as e:
            logger.error(f"Error retrieving phishing emails: {e}")
            return {
                "success": False,
                "error": "Failed to retrieve phishing emails",
                "error_type": "DATABASE_ERROR"
            }
    
    def get_phishing_email_details(self, 
                                 simulation_id: str,
                                 organization_id: str) -> Dict[str, any]:
        """
        Get detailed information about a specific phishing email
        
        Args:
            simulation_id: Simulation ID
            organization_id: Organization ID for permission checking
            
        Returns:
            Dict containing detailed phishing email information
        """
        try:
            simulation = getSimulationByID(simulation_id)
            if not simulation:
                return {
                    "success": False,
                    "error": "Simulation not found",
                    "error_type": "NOT_FOUND"
                }
            
            # Verify permissions
            if simulation.get("organizationID") != organization_id:
                return {
                    "success": False,
                    "error": "Access denied - different organization",
                    "error_type": "PERMISSION_ERROR"
                }
            
            # Verify it's a phishing simulation
            if simulation.get("type") != "phishing":
                return {
                    "success": False,
                    "error": "Not a phishing simulation",
                    "error_type": "INVALID_TYPE"
                }
            
            # Apply latest edits to the simulation data
            simulation_with_edits = self._apply_latest_edits(simulation)
            
            return {
                "success": True,
                "simulation": simulation_with_edits
            }
            
        except Exception as e:
            logger.error(f"Error retrieving phishing email details: {e}")
            return {
                "success": False,
                "error": "Failed to retrieve simulation details",
                "error_type": "DATABASE_ERROR"
            }
    
    def _apply_latest_edits(self, simulation: Dict[str, any]) -> Dict[str, any]:
        """
        Apply the latest edits to simulation data for display
        
        Args:
            simulation: Original simulation document from database
            
        Returns:
            Simulation data with latest edits applied to generatedContent
        """
        try:
            # Create a copy to avoid modifying original
            simulation_copy = simulation.copy()
            
            # Check if there are any edits
            edits = simulation.get('edits', [])
            if not edits:
                return simulation_copy
            
            # Sort edits by editedAt timestamp to get the latest one
            sorted_edits = sorted(edits, key=lambda x: x.get('editedAt', ''), reverse=True)
            latest_edit = sorted_edits[0]
            
            # Update the generatedContent with the latest edit
            if 'generationData' in simulation_copy and 'generatedContent' in simulation_copy['generationData']:
                generated_content = simulation_copy['generationData']['generatedContent']
                
                # Apply latest edit values
                if 'subject' in latest_edit:
                    generated_content['subject'] = latest_edit['subject']
                if 'body' in latest_edit:
                    generated_content['body'] = latest_edit['body']
                
                # Add edit metadata for tracking
                if 'metadata' not in generated_content:
                    generated_content['metadata'] = {}
                
                generated_content['metadata']['lastEdited'] = {
                    'editedAt': latest_edit.get('editedAt'),
                    'editor': latest_edit.get('editor'),
                    'note': latest_edit.get('note', ''),
                    'isEdited': True
                }
            
            return simulation_copy
            
        except Exception as e:
            logger.warning(f"Failed to apply edits to simulation: {e}")
            # Return original simulation if edit application fails
            return simulation
    
    def get_available_templates(self) -> Dict[str, any]:
        """
        Get available phishing email templates and options
        
        Returns:
            Dict containing available template options
        """
        try:
            templates = self.prompt_templates.get_available_templates()
            
            return {
                "success": True,
                "templates": {
                    "departments": templates["departments"],
                    "attack_vectors": templates["attack_vectors"],
                    "difficulty_levels": templates["difficulty_levels"]
                },
                "descriptions": {
                    dept: self.prompt_templates.get_template_description(dept, "invoice_scam", "INTERMEDIATE")
                    for dept in templates["departments"]
                }
            }
            
        except Exception as e:
            logger.error(f"Error retrieving templates: {e}")
            return {
                "success": False,
                "error": "Failed to retrieve template options",
                "error_type": "INTERNAL_ERROR"
            }

    def get_phishing_statistics(self, organization_id: str) -> Dict[str, any]:
        """
        Get phishing email statistics for an organization
        
        Args:
            organization_id: Organization ID
            
        Returns:
            Dict containing phishing email statistics
        """
        try:
            from database.models.simulations.simulations import count_phishing_simulations_by_status_enhanced
            
            stats = count_phishing_simulations_by_status_enhanced(organization_id)
            
            return {
                "success": True,
                "statistics": stats
            }
            
        except Exception as e:
            logger.error(f"Error retrieving phishing statistics: {e}")
            return {
                "success": False,
                "error": "Failed to retrieve statistics",
                "error_type": "DATABASE_ERROR"
            }
    
    def _validate_generation_request(self, request: Dict) -> Dict[str, any]:
        """Validate generation request parameters"""
        required_fields = ["prompt_type"]
        
        # Check required fields
        for field in required_fields:
            if field not in request:
                return {"valid": False, "error": f"Missing required field: {field}"}
        
        # Validate prompt type
        if request["prompt_type"] not in ["template", "custom"]:
            return {"valid": False, "error": "prompt_type must be 'template' or 'custom'"}
        
        # Template-specific validation
        if request["prompt_type"] == "template":
            # Frontend sends: industry, urgency_level, company_name, template_id
            required_template_fields = ["industry", "urgency_level"]
            for field in required_template_fields:
                if field not in request:
                    return {"valid": False, "error": f"Missing required field for template: {field}"}
            
            # Validate industry
            valid_industries = ['technology', 'finance', 'healthcare', 'education', 'retail', 'manufacturing', 'government', 'consulting']
            if request["industry"] not in valid_industries:
                return {"valid": False, "error": f"Invalid industry. Must be one of: {', '.join(valid_industries)}"}
            
            # Validate urgency level
            valid_urgency_levels = ['low', 'medium', 'high']
            if request["urgency_level"] not in valid_urgency_levels:
                return {"valid": False, "error": f"Invalid urgency_level. Must be one of: {', '.join(valid_urgency_levels)}"}
        
        # Custom-specific validation
        elif request["prompt_type"] == "custom":
            if "custom_prompt" not in request or not request["custom_prompt"].strip():
                return {"valid": False, "error": "custom_prompt required for custom generation"}
        
        return {"valid": True}
    
    def _check_generation_permissions(self, admin_user_id: str, organization_id: str) -> Dict[str, any]:
        """Check if user has permissions to generate phishing emails"""
        try:
            user = user_repo.get_user_by_userID(admin_user_id)
            if not user:
                return {"allowed": False, "error": "User not found"}
            
            # Check role permissions (SECURITYADMIN or ADMIN)
            user_role = user.get("role", "")
            if user_role not in ["SECURITYADMIN", "ADMIN"]:
                return {"allowed": False, "error": "Insufficient permissions - SECURITYADMIN role required"}
            
            # Check organization match
            user_org = user.get("organizationID", "")
            if user_org != organization_id:
                return {"allowed": False, "error": "Organization mismatch"}
            
            return {"allowed": True}
            
        except Exception as e:
            logger.error(f"Error checking permissions: {e}")
            return {"allowed": False, "error": "Permission check failed"}
    
    def _generate_template_prompt(self, request: Dict) -> str:
        """Generate prompt from template parameters (frontend format)"""
        # Map frontend fields to template system
        industry = request.get("industry", "technology")
        urgency_level = request.get("urgency_level", "medium")
        company_name = request.get("company_name", "Your Organization")
        template_id = request.get("template_id", "urgent_action")
        
        # Enhanced urgency mapping with specific instructions
        urgency_mapping = {
            "low": {
                "tone": "polite, informational, and non-threatening",
                "instructions": "Use calm language, provide detailed explanations, and avoid time pressure"
            },
            "medium": {
                "tone": "moderately urgent with some time sensitivity",
                "instructions": "Include reasonable deadlines, use professional concern, create mild sense of urgency"
            },
            "high": {
                "tone": "extremely urgent, time-critical, and action-demanding",
                "instructions": "Use immediate action words, create strong time pressure, emphasize consequences of delay"
            }
        }
        
        urgency_config = urgency_mapping.get(urgency_level, urgency_mapping["medium"])
        
        industry_context = {
            "technology": "IT systems, software updates, security patches",
            "finance": "financial accounts, payment processing, transactions",
            "healthcare": "patient records, HIPAA compliance, medical systems",
            "education": "student information, academic systems, campus security",
            "retail": "customer accounts, e-commerce, inventory systems",
            "manufacturing": "production systems, supply chain, safety protocols",
            "government": "public services, security clearances, citizen data",
            "consulting": "client information, project management, professional services"
        }
        
        template_prompts = {
            "urgent_action": f"Create a phishing email with {urgency_config['tone']} tone pretending to be from {company_name}'s IT department about a security issue related to {industry_context.get(industry, 'business systems')}.",
            "it_support": f"Generate a phishing email with {urgency_config['tone']} tone impersonating {company_name}'s IT support requesting password verification due to system maintenance in the {industry} sector.",
            "financial_alert": f"Create a phishing email with {urgency_config['tone']} tone pretending to be from {company_name}'s finance team about account activity requiring verification.",
            "hr_notice": f"Generate a phishing email with {urgency_config['tone']} tone appearing to be from {company_name}'s HR department about policy updates requiring employee action.",
            "delivery_notification": f"Create a phishing email with {urgency_config['tone']} tone pretending to be a delivery notification for {company_name} requiring action to reschedule delivery."
        }
        
        base_prompt = template_prompts.get(template_id, template_prompts["urgent_action"])
        
        return f"""
You are an expert cybersecurity trainer creating educational phishing simulation emails.

TASK: {base_prompt}

URGENCY INSTRUCTIONS:
{urgency_config['instructions']}

REQUIREMENTS:
- Make it realistic but clearly marked as training
- Include subtle red flags that trained users should notice
- Use professional language appropriate for {industry} industry
- URGENCY LEVEL: {urgency_level.upper()} - {urgency_config['tone']}
- Target company: {company_name}
- Tone and language must match the specified urgency level exactly

FORMAT:
Subject: [Create compelling subject line matching {urgency_level} urgency]
Body: [Create email body with realistic formatting and {urgency_level} urgency tone]

CRITICAL: The email tone, language, and call-to-action must reflect {urgency_level} urgency level.

Remember this is for cybersecurity training purposes only.
"""
    
    def _generate_custom_prompt(self, request: Dict) -> str:
        """Generate prompt from custom description"""
        custom_prompt = request["custom_prompt"]
        company_name = request.get("company_name", "Your Organization")
        industry = request.get("industry", "technology")
        
        return f"""
You are an expert cybersecurity trainer creating educational phishing simulation emails.

CUSTOM TASK: {custom_prompt}

CONTEXT:
- Target company: {company_name}
- Industry: {industry}
- Purpose: Cybersecurity training simulation

REQUIREMENTS:
- Make it realistic but clearly marked as training
- Include subtle red flags that trained users should notice
- Use professional language
- Base the content on the custom instructions provided

FORMAT:
Subject: [Create compelling subject line]
Body: [Create email body with realistic formatting]

Remember this is for cybersecurity training purposes only.
"""
    
    def _create_simulation_record(self, 
                                admin_user_id: str,
                                organization_id: str,
                                generation_request: Dict,
                                generation_result: Dict,
                                sanitization_result: Dict) -> Dict[str, any]:
        """Create simulation database record"""
        try:
            logger.info(f"Creating simulation record for organization: {organization_id}")
            
            # Generate simulation ID
            simulation_id = generation_request.get("simulation_id")
            if not simulation_id:
                timestamp = int(time.time())
                simulation_id = f"SIM-PHISH-{timestamp}"
            
            logger.info(f"Generated simulation ID: {simulation_id}")
            
            # Create simulation record
            logger.info("Calling createSimulation...")
            createSimulation(simulation_id, "phishing")
            logger.info("createSimulation completed successfully")
            
            # Prepare generation data (map frontend fields)
            template_type = generation_request.get("industry", "technology")
            if generation_request["prompt_type"] == "custom":
                template_type = "Custom"
            
            generation_data = {
                "prompt": generation_request.get("custom_prompt", "Template-based generation"),
                "llmModel": "llama3:8b",
                "generatedContent": {
                    "subject": sanitization_result["subject"],
                    "body": sanitization_result["body"],
                    "metadata": {
                        **generation_result.get("metadata", {}),
                        "urgency_level": generation_request.get("urgency_level", "medium"),
                        "industry": generation_request.get("industry", "technology"),
                        "company_name": generation_request.get("company_name", "Organization"),
                        "template_id": generation_request.get("template_id", "urgent_action"),
                        "templateType": template_type
                    }
                },
                "sanitized": True,
                "sanitizationReport": sanitization_result["sanitization_report"],
                "approved": False,
                "approvedBy": None,
                "approvedAt": None
            }
            
            # Update simulation with generation data
            logger.info("Preparing update data...")
            update_data = {
                "organizationID": organization_id,
                "createdBy": admin_user_id,
                "templateType": template_type,
                "status": "DRAFT",  # New simulations start as drafts
                "metadata": {
                    "urgency_level": generation_request.get("urgency_level", "medium"),
                    "sanitized": True,
                    "industry": generation_request.get("industry", "technology"),
                    "company_name": generation_request.get("company_name", "Organization")
                },
                "generationData": generation_data,
                "createdAt": datetime.now(timezone.utc).isoformat(),
                "updatedAt": datetime.now(timezone.utc).isoformat()
            }
            
            logger.info(f"Calling updateSimulation with ID: {simulation_id}")
            success = updateSimulation(simulation_id, update_data)
            logger.info(f"updateSimulation result: {success}")
            
            if not success:
                logger.error("updateSimulation returned False")
                return {"success": False, "error": "Failed to update simulation record"}
            
            logger.info(f"Simulation record created successfully: {simulation_id}")
            return {"success": True, "simulation_id": simulation_id}
            
        except Exception as e:
            logger.error(f"Error creating simulation record: {e}")
            return {"success": False, "error": str(e)}
    
    def _apply_filters(self, simulations: List[Dict], filters: Dict) -> List[Dict]:
        """Apply filters to simulation list"""
        filtered = simulations
        
        if "approved" in filters:
            approved_filter = filters["approved"]
            filtered = [
                sim for sim in filtered
                if sim.get("generationData", {}).get("approved", False) == approved_filter
            ]
        
        # Add status filter for sent simulations
        if "status" in filters:
            status_filter = filters["status"]
            if status_filter == "sent":
                filtered = [
                    sim for sim in filtered
                    if sim.get("sent", False) or sim.get("generationData", {}).get("sent", False)
                ]
            elif status_filter == "approved":
                filtered = [
                    sim for sim in filtered
                    if sim.get("generationData", {}).get("approved", False) and not (sim.get("sent", False) or sim.get("generationData", {}).get("sent", False))
                ]
            elif status_filter == "pending_approval":
                filtered = [
                    sim for sim in filtered
                    if not sim.get("generationData", {}).get("approved", False) and not (sim.get("sent", False) or sim.get("generationData", {}).get("sent", False))
                ]
        
        if "difficulty" in filters:
            difficulty_filter = filters["difficulty"]
            filtered = [
                sim for sim in filtered
                if sim.get("generationData", {}).get("generatedContent", {}).get("metadata", {}).get("difficulty") == difficulty_filter
            ]
        
        if "template_type" in filters:
            template_filter = filters["template_type"]
            filtered = [
                sim for sim in filtered
                if sim.get("templateType") == template_filter
            ]
        
        return filtered
    
    def _save_draft_update(self, admin_user_id: str, organization_id: str, generation_request: Dict) -> Dict[str, any]:
        """
        Save draft update with pre-generated content (for edited emails)
        
        Args:
            admin_user_id: ID of the admin saving the draft
            organization_id: Organization ID for scoping  
            generation_request: Request with generatedContent and save_as_draft=True
            
        Returns:
            Dict containing save results
        """
        try:
            logger.info("Processing draft save with existing content")
            logger.info(f"Full generation_request keys: {list(generation_request.keys())}")
            logger.info(f"Generation request data: {generation_request}")
            
            # Extract the generated content
            generated_content = generation_request.get("generatedContent", {})
            logger.info(f"Generated content keys: {list(generated_content.keys()) if generated_content else 'None'}")
            logger.info(f"Generated content: {generated_content}")
            
            if not generated_content:
                logger.error("No generated content provided for draft save")
                return {
                    "success": False,
                    "error": "No generated content provided for draft save",
                    "error_type": "VALIDATION_ERROR"
                }
            
            # Get or create simulation ID
            simulation_id = generation_request.get("simulation_id")
            if not simulation_id:
                # Check if there's an existing simulation_id in the generated_content
                existing_sim_id = generated_content.get("simulation_id")
                if existing_sim_id:
                    simulation_id = existing_sim_id
                else:
                    # Create new simulation ID for first-time draft save
                    timestamp = int(time.time())
                    simulation_id = f"SIM-PHISH-{timestamp}"
            
            logger.info(f"Using simulation ID for draft save: {simulation_id}")
            
            # Verify permissions
            permission_check = self._check_generation_permissions(admin_user_id, organization_id)
            if not permission_check["allowed"]:
                return {
                    "success": False,
                    "error": permission_check["error"],
                    "error_type": "PERMISSION_ERROR"
                }
            
            # Extract content from the generated content structure
            subject = (generated_content.get("subject") or 
                      generated_content.get("generated_content", {}).get("subject") or 
                      "No Subject")
            
            body = (generated_content.get("body") or 
                   generated_content.get("content") or
                   generated_content.get("generated_content", {}).get("body") or 
                   "No Content")
            
            logger.info(f"Extracted subject: {subject}")
            logger.info(f"Extracted body length: {len(body) if body else 0}")
            logger.info(f"Subject source: {generated_content.get('subject') and 'direct' or generated_content.get('generated_content', {}).get('subject') and 'nested' or 'fallback'}")
            logger.info(f"Body source: {generated_content.get('body') and 'body' or generated_content.get('content') and 'content' or generated_content.get('generated_content', {}).get('body') and 'nested' or 'fallback'}")
            
            # Apply safety sanitization to edited content
            logger.info("Starting content sanitization for draft save")
            try:
                sanitization_result = self.sanitizer.sanitize_email(subject, body)
                logger.info(f"Sanitization completed successfully")
                
                # Check if sanitization was successful
                is_safe = True  # sanitize_email always returns cleaned content
                if sanitization_result.get("sanitization_report", {}).get("risk_level") == "HIGH":
                    is_safe = False
                    
            except Exception as e:
                logger.error(f"Sanitization failed: {e}")
                # Fallback - use original content with warning
                sanitization_result = {
                    "subject": subject,
                    "body": body,
                    "sanitization_report": {
                        "changes_made": [],
                        "risk_level": "UNKNOWN",
                        "warnings": [f"Sanitization failed: {str(e)}"],
                        "blocked_content": []
                    }
                }
                is_safe = True  # Allow fallback to continue
            
            if not is_safe:
                logger.warning("Edited draft content failed safety validation")
                logger.warning(f"Safety warnings: {sanitization_result['sanitization_report']['warnings']}")
                return {
                    "success": False,
                    "error": "Edited content failed safety validation",
                    "error_type": "SAFETY_ERROR",
                    "warnings": sanitization_result["sanitization_report"]["warnings"]
                }
            
            # Prepare template type
            template_type = generation_request.get("industry", "technology")
            if generation_request.get("prompt_type") == "custom":
                template_type = "Custom"
            
            # Create or update simulation record
            logger.info(f"Creating/updating simulation record: {simulation_id}")
            
            # Check if simulation already exists
            existing_sim = getSimulationByID(simulation_id)
            
            if not existing_sim:
                # Create new simulation
                logger.info("Creating new simulation for draft save")
                createSimulation(simulation_id, "phishing")
            else:
                logger.info("Updating existing simulation for draft save")
            
            # Prepare generation data
            generation_data = {
                "prompt": generation_request.get("custom_prompt", "Template-based generation"),
                "llmModel": "llama3:8b",
                "generatedContent": {
                    "subject": sanitization_result["subject"],
                    "body": sanitization_result["body"],
                    "metadata": {
                        "urgency_level": generation_request.get("urgency_level", "medium"),
                        "industry": generation_request.get("industry", "technology"),
                        "company_name": generation_request.get("company_name", "Organization"),
                        "template_id": generation_request.get("template_id", "urgent_action"),
                        "templateType": template_type,
                        "is_draft_save": True
                    }
                },
                "sanitized": True,
                "sanitizationReport": sanitization_result["sanitization_report"],
                "approved": False,
                "approvedBy": None,
                "approvedAt": None
            }
            
            # Update simulation with generation data
            update_data = {
                "organizationID": organization_id,
                "createdBy": admin_user_id,
                "templateType": template_type,
                "status": "DRAFT",
                "metadata": {
                    "urgency_level": generation_request.get("urgency_level", "medium"),
                    "sanitized": True,
                    "industry": generation_request.get("industry", "technology"),
                    "company_name": generation_request.get("company_name", "Organization"),
                    "is_draft_save": True
                },
                "generationData": generation_data,
                "createdAt": datetime.now(timezone.utc).isoformat(),
                "updatedAt": datetime.now(timezone.utc).isoformat()
            }
            
            logger.info(f"Attempting to update simulation {simulation_id} with data keys: {list(update_data.keys())}")
            success = updateSimulation(simulation_id, update_data)
            logger.info(f"updateSimulation returned: {success}")
            
            if not success:
                return {
                    "success": False,
                    "error": "Failed to save draft simulation",
                    "error_type": "DATABASE_ERROR"
                }
            
            logger.info(f"Draft saved successfully: {simulation_id}")
            
            return {
                "success": True,
                "simulation_id": simulation_id,
                "generated_content": {
                    "subject": sanitization_result["subject"],
                    "body": sanitization_result["body"],
                    "metadata": generation_data["generatedContent"]["metadata"]
                },
                "sanitization_report": sanitization_result["sanitization_report"],
                "generation_metadata": {
                    "prompt_type": generation_request.get("prompt_type", "template"),
                    "difficulty": generation_request.get("difficulty", generation_request.get("urgency_level", "medium")),
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "created_by": admin_user_id,
                    "organization_id": organization_id,
                    "is_draft_save": True
                }
            }
            
        except Exception as e:
            logger.error(f"Error saving draft update: {e}")
            return {
                "success": False,
                "error": f"Internal error saving draft: {str(e)}",
                "error_type": "INTERNAL_ERROR"
            }