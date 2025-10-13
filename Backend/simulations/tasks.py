from celery import shared_task
import time
from database.models.users.users import get_user_by_userID

# Optional NLP imports
try:
    from ml.nlp.generator import email_generator
    from ml.nlp.difficulty_scaler import difficulty_scaler
    from ml.nlp.utils import email_cleaner
    NLP_AVAILABLE = True
except ImportError:
    NLP_AVAILABLE = False

@shared_task
def run_simulation_task(simulationID, targetUsers):
    """
    Background task to run a simulation with AI-generated emails.
    """
    results = []
    
    if not NLP_AVAILABLE:
        # Fallback to basic simulation
        for user_id in targetUsers:
            time.sleep(2)
            print(f"Simulation {simulationID} completed for {user_id} (basic mode)")
            results.append({
                'user_id': user_id,
                'status': 'sent_basic',
                'email_subject': 'Basic Simulation Email'
            })
        return f"Simulation {simulationID} processed for {len(targetUsers)} users (basic mode)"
    
    for user_id in targetUsers:
        try:
            # Get user data for personalization
            user_data = get_user_by_userID(user_id) or {
                'department': 'General',
                'individual_risk': 0.5
            }
            
            # Generate simulation parameters
            sim_params = difficulty_scaler.get_simulation_parameters(user_data)
            
            # Generate personalized email
            generated_email = email_generator.generate_email(
                department=sim_params['department'],
                risk_level=sim_params['risk_level'],
                difficulty=sim_params['difficulty'],
                tone=sim_params['tone']
            )
            
            # Clean and validate email
            clean_email = email_cleaner.clean_email_content(generated_email)
            safety_check = email_cleaner.validate_email_safety(clean_email)
            
            if safety_check['is_safe']:
                # TODO: Send email to user
                print(f"✅ Simulation email generated for {user_id}")
                print(f"📧 Subject: {clean_email['subject']}")
                results.append({
                    'user_id': user_id,
                    'status': 'sent',
                    'email_subject': clean_email['subject'],
                    'difficulty': sim_params['difficulty']
                })
            else:
                print(f"⚠️ Email failed safety check for {user_id}: {safety_check['issues']}")
                results.append({
                    'user_id': user_id,
                    'status': 'failed_safety',
                    'issues': safety_check['issues']
                })
            
            time.sleep(1)  # Rate limiting
            
        except Exception as e:
            print(f"❌ Error generating simulation for {user_id}: {e}")
            results.append({
                'user_id': user_id,
                'status': 'error',
                'error': str(e)
            })
    
    # TODO: Log results to SIEM
    print(f"Simulation {simulationID} completed: {len(results)} emails processed")
    return {
        'simulation_id': simulationID,
        'total_users': len(targetUsers),
        'results': results,
        'success_count': len([r for r in results if r['status'] == 'sent'])
    }

@shared_task
def generate_simulation_email_task(user_id, simulation_type="phishing"):
    """
    Generate a single simulation email for a user.
    """
    if not NLP_AVAILABLE:
        return {
            'user_id': user_id,
            'email': {
                'subject': 'Basic Simulation Email',
                'body': 'This is a basic simulation email for training purposes.'
            },
            'status': 'basic_mode'
        }
    
    try:
        # Get user data
        user_data = get_user_by_userID(user_id) or {
            'department': 'General',
            'individual_risk': 0.5
        }
        
        # Generate parameters
        sim_params = difficulty_scaler.get_simulation_parameters(user_data)
        
        # Generate email
        email = email_generator.generate_email(
            department=sim_params['department'],
            risk_level=sim_params['risk_level'],
            difficulty=sim_params['difficulty']
        )
        
        # Clean and validate
        clean_email = email_cleaner.clean_email_content(email)
        
        return {
            'user_id': user_id,
            'email': clean_email,
            'parameters': sim_params,
            'status': 'success'
        }
        
    except Exception as e:
        return {
            'user_id': user_id,
            'status': 'error',
            'error': str(e)
        }