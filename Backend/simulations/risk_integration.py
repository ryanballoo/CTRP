"""
Simulation Risk Integration
Direct integration points for simulation completion
"""
from tasks.risk_lifecycle_tasks import update_user_risk_score
import logging

logger = logging.getLogger(__name__)

def trigger_risk_update_on_simulation(user_id, simulation_id, simulation_result):
    """
    Direct trigger for risk update when simulation is completed
    
    Args:
        user_id: User who completed simulation
        simulation_id: Simulation ID
        simulation_result: Performance data
    """
    try:
        # Add simulation context
        simulation_result['simulation_id'] = simulation_id
        
        # Trigger async risk update
        task = update_user_risk_score.delay(
            user_id=user_id,
            trigger_source="SIMULATION",
            simulation_data=simulation_result
        )
        
        logger.info(f"Risk update task {task.id} queued for user {user_id} after simulation {simulation_id}")
        
        return {
            "success": True,
            "task_id": task.id,
            "message": "Risk update queued"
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