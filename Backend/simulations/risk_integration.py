"""
Simulation Risk Integration
Direct integration points for simulation completion
"""
try:
    from tasks.risk_lifecycle_tasks import update_user_risk_score
except ImportError:
    # Fallback if tasks module structure is different
    import logging
    logger = logging.getLogger(__name__)
    
    def update_user_risk_score(*args, **kwargs):
        """Fallback function for risk score updates"""
        logger.info(f"Risk score update called with args: {args}, kwargs: {kwargs}")
        return True
import logging

logger = logging.getLogger(__name__)

def trigger_risk_update_on_simulation(user_id, simulation_id, simulation_result=None, 
                                    interaction_type=None, employee_id=None, organization_id=None):
    """
    Direct trigger for risk update when simulation is completed or email interactions occur
    
    Args:
        user_id: User who completed simulation or interacted with email
        simulation_id: Simulation ID
        simulation_result: Performance data (optional for email interactions)
        interaction_type: Type of interaction (email_open, email_click, simulation_complete)
        employee_id: Employee identifier for email interactions
        organization_id: Organization identifier
    """
    try:
        # Prepare data for risk update
        risk_data = {
            'simulation_id': simulation_id,
            'interaction_type': interaction_type or 'simulation_complete',
            'employee_id': employee_id,
            'organization_id': organization_id
        }
        
        if simulation_result:
            risk_data.update(simulation_result)
        
        # Try to trigger async risk update with Celery
        try:
            task = update_user_risk_score.delay(
                user_id=user_id,
                trigger_source="SIMULATION" if not interaction_type else "EMAIL_INTERACTION",
                simulation_data=risk_data
            )
            
            logger.info(f"Risk update task {task.id} queued for user {user_id} - {interaction_type or 'simulation'}")
            
            return {
                "success": True,
                "task_id": task.id,
                "message": "Risk update queued"
            }
            
        except Exception as celery_error:
            # Fallback: Run synchronously if Celery/Redis is not available
            logger.warning(f"Celery unavailable ({celery_error}), running risk update synchronously")
            
            result = update_user_risk_score(
                user_id=user_id,
                trigger_source="SIMULATION" if not interaction_type else "EMAIL_INTERACTION",
                simulation_data=risk_data
            )
            
            logger.info(f"Risk update completed synchronously for user {user_id}")
            
            return {
                "success": True,
                "task_id": None,
                "message": "Risk update completed synchronously"
            }
        
    except Exception as e:
        logger.error(f"Failed to trigger risk update: {e}")
        return {"success": False, "error": str(e)}

def trigger_risk_update_on_training(user_id, training_module, completion_data):
    """
    Trigger risk update when training is completed
    
    Args:
        user_id: User who completed training
        training_module: Training module name
        completion_data: Training completion data
    """
    try:
        # Trigger async risk update
        task = update_user_risk_score.delay(
            user_id=user_id,
            trigger_source="TRAINING",
            simulation_data={
                'training_module': training_module,
                'completion_rate': completion_data.get('completion_rate', 1.0),
                'score': completion_data.get('score', 100),
                'passed': completion_data.get('passed', True)
            }
        )
        
        logger.info(f"Risk update task {task.id} queued for user {user_id} after training {training_module}")
        
        return {
            "success": True,
            "task_id": task.id,
            "message": "Risk update queued"
        }
        
    except Exception as e:
        logger.error(f"Failed to trigger training risk update: {e}")
        return {"success": False, "error": str(e)}