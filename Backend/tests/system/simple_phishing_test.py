#!/usr/bin/env python
"""
Simple Phishing Generation Test with Better Error Handling
"""
import os
import sys
import django

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()

from ml.nlp.phishing_generator.llama3_handler import LLaMA3Handler
from ml.nlp.phishing_generator.prompt_templates import PhishingPromptTemplates, DepartmentType, AttackVector, DifficultyLevel
from ml.nlp.phishing_generator.sanitizer import PhishingContentSanitizer

def test_components():
    """Test each component individually"""
    print("🧪 Testing Phishing Generation Components")
    print("=" * 50)
    
    # Test 1: Basic Connectivity
    print("\n1️⃣ Testing Ollama Connection...")
    handler = LLaMA3Handler()
    connection_result = handler.test_connection()
    print(f"   Result: {connection_result}")
    
    if not connection_result["success"]:
        print("❌ Cannot proceed - Ollama not available")
        return
    
    print(f"   ✅ Connected using model: {handler.model_name}")
    
    # Test 2: Prompt Templates
    print("\n2️⃣ Testing Prompt Templates...")
    templates = PhishingPromptTemplates()
    available_templates = templates.get_available_templates()
    print(f"   Available departments: {available_templates['departments']}")
    print(f"   Available attack vectors: {available_templates['attack_vectors']}")
    print(f"   Available difficulty levels: {available_templates['difficulty_levels']}")
    
    # Generate a simple prompt
    simple_prompt = templates.get_custom_prompt(
        "Create a simple phishing email about account verification",
        DifficultyLevel.BEGINNER
    )
    print(f"   ✅ Generated custom prompt: {len(simple_prompt)} characters")
    
    # Test 3: Content Sanitizer
    print("\n3️⃣ Testing Content Sanitizer...")
    sanitizer = PhishingContentSanitizer()
    
    test_content = {
        "subject": "Urgent: Verify your account at https://malicious-site.com",
        "body": "Click here: https://bad-link.com to verify your account immediately!"
    }
    
    sanitized = sanitizer.sanitize_email(test_content["subject"], test_content["body"])
    print(f"   Original subject: {test_content['subject']}")
    print(f"   Sanitized subject: {sanitized['subject']}")
    print(f"   Changes made: {len(sanitized['sanitization_report']['changes_made'])}")
    print(f"   Safety status: {sanitized['is_safe']}")
    print("   ✅ Content sanitization working")
    
    # Test 4: Simple Generation (with reduced timeout)
    print("\n4️⃣ Testing Simple Email Generation...")
    
    # Use a very simple prompt for Gemma
    simple_prompt = """Generate a short phishing email about account verification.

Return ONLY this JSON format:
{
    "subject": "Your subject here",
    "body": "Your email body here"
}

Keep it short and simple."""
    
    print("   Generating with simple prompt...")
    try:
        # Reduce timeout for testing
        handler.timeout = 30
        result = handler.generate_phishing_email(
            prompt=simple_prompt,
            temperature=0.5,  # Lower temperature for more consistent output
            max_tokens=200    # Much smaller for faster generation
        )
        
        if result["success"]:
            print(f"   ✅ Generation successful!")
            print(f"   Subject: {result['subject']}")
            print(f"   Body: {result['body'][:100]}...")
            
            # Test sanitization on generated content
            sanitized = sanitizer.sanitize_email(result["subject"], result["body"])
            print(f"   Sanitized successfully: {sanitized['is_safe']}")
            
        else:
            print(f"   ❌ Generation failed: {result['error']}")
            
    except Exception as e:
        print(f"   ❌ Generation error: {e}")
    
    print("\n✅ Component testing complete!")

def test_service_layer():
    """Test the service layer integration"""
    print("\n🔧 Testing Service Layer Integration...")
    
    try:
        from ml.services.phishing_service import PhishingGenerationService
        
        # Initialize service
        service = PhishingGenerationService()
        
        # Test available templates
        templates_result = service.get_available_templates()
        if templates_result["success"]:
            print("   ✅ Service layer templates working")
        else:
            print(f"   ❌ Service templates failed: {templates_result['error']}")
        
        # Test connection through service
        connection_result = service.llama_handler.test_connection()
        if connection_result["success"]:
            print("   ✅ Service layer connection working")
        else:
            print(f"   ❌ Service connection failed: {connection_result['error']}")
            
    except Exception as e:
        print(f"   ❌ Service layer error: {e}")

if __name__ == "__main__":
    test_components()
    test_service_layer()
    
    print("\n🎯 Next Steps:")
    print("   1. Wait for LLaMA 3 download to complete")
    print("   2. Test with LLaMA 3 model for better results")
    print("   3. Start Django server to test API endpoints")
    print("   4. Test full workflow with authentication")