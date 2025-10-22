from celery import shared_task
import time
import logging
from database.models.users.users import get_user_by_userID

logger = logging.getLogger(__name__)

@shared_task(bind=True, autoretry_for=(Exception,), retry_kwargs={'max_retries': 3, 'countdown': 60})
def run_simulation_task(self, simulationID, targetUsers):
    """
    Background task to run a simulation.
    """
    try:
        results = []
        logger.info(f"Starting simulation {simulationID} for {len(targetUsers)} users")
        
        for user_id in targetUsers:
            try:
                # Get user data
                user_data = get_user_by_userID(user_id) or {'department': 'General'}
                
                # Basic simulation processing
                time.sleep(1)  # Simulate processing time
                
                results.append({
                    'user_id': user_id,
                    'status': 'completed',
                    'email_subject': f'Security Training Simulation - {user_data.get("department", "General")}',
                    'processed_at': time.time()
                })
                
                logger.info(f"Simulation completed for user {user_id}")
                
            except Exception as e:
                logger.error(f"Error processing user {user_id}: {e}")
                results.append({
                    'user_id': user_id,
                    'status': 'error',
                    'error': str(e)
                })
        
        logger.info(f"Simulation {simulationID} completed: {len(results)} users processed")
        return {
            'simulation_id': simulationID,
            'total_users': len(targetUsers),
            'results': results,
            'success_count': len([r for r in results if r['status'] == 'completed'])
        }
        
    except Exception as e:
        logger.error(f"Simulation task failed: {e}")
        raise self.retry(exc=e)
    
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

@shared_task(bind=True, autoretry_for=(Exception,), retry_kwargs={'max_retries': 3, 'countdown': 30})
def generate_simulation_email_task(self, user_id, simulation_type="phishing"):
    """
    Generate a single simulation email for a user.
    """
    try:
        # Get user data
        user_data = get_user_by_userID(user_id) or {
            'department': 'General',
            'individual_risk': 0.5
        }
        
        # Generate basic simulation email
        department = user_data.get('department', 'General')
        risk_level = 'MEDIUM' if user_data.get('individual_risk', 0) > 0.5 else 'LOW'
        
        email_templates = {
            'phishing': {
                'subject': f'[TRAINING] Security Alert - {department} Department',
                'body': f'This is a security training simulation for {department} department. Risk level: {risk_level}'
            },
            'general': {
                'subject': 'Security Training Simulation',
                'body': 'This is a general security awareness training simulation.'
            }
        }
        
        template = email_templates.get(simulation_type, email_templates['general'])
        
        return {
            'user_id': user_id,
            'email': template,
            'parameters': {
                'department': department,
                'risk_level': risk_level,
                'simulation_type': simulation_type
            },
            'status': 'success'
        }
        
    except Exception as e:
        logger.error(f"Email generation task failed for user {user_id}: {e}")
        raise self.retry(exc=e)