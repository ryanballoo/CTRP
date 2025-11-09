"""
Risk Scoring Lifecycle Celery Tasks
"""
from celery import shared_task
from utils.risk_data_router import archive_and_update_risk_data, process_simulation_result, process_ml_prediction
from ml.models.risk_scoring import risk_scoring_ensemble
from ml.data.collectors import MLDataCollector
import logging

logger = logging.getLogger(__name__)

@shared_task
def update_user_risk_score(user_id, trigger_source="SIMULATION", simulation_data=None):
    """
    Celery task to update user risk score after simulation/training completion
    
    Args:
        user_id: User ID to update
        trigger_source: Source of the trigger (SIMULATION, TRAINING, etc.)
        simulation_data: Simulation result data if applicable
    """
    try:
        logger.info(f"Starting risk score update for user {user_id} (trigger: {trigger_source})")
        
        # Step 1: Process simulation result if provided
        if simulation_data and trigger_source == "SIMULATION":
            result = process_simulation_result(user_id, simulation_data)
            logger.info(f"Simulation-based risk update completed for {user_id}: {result}")
            return result
        
        # Step 2: Use ML prediction if model is available
        try:
            data_collector = MLDataCollector()
            user_behavior_data = data_collector.collect_user_data(user_id)
            
            if risk_scoring_ensemble.is_trained:
                prediction = risk_scoring_ensemble.predict_risk(user_behavior_data)
                result = process_ml_prediction(user_id, prediction)
                logger.info(f"ML-based risk update completed for {user_id}: {result}")
                return result
        except Exception as ml_error:
            logger.warning(f"ML prediction failed for {user_id}: {ml_error}")
        
        # Step 3: Fallback to simple calculation
        from database.models.mongoConnection import db
        users_collection = db['users']
        user = users_collection.find_one({"userID": user_id})
        
        if not user:
            return {"success": False, "error": "User not found"}
        
        # Simple risk calculation based on user data
        base_risk = 50
        if user.get('failed_simulations', 0) > 2:
            base_risk += 20
        if user.get('training_completion_rate', 1.0) < 0.7:
            base_risk += 15
        
        final_risk_score = max(0, min(100, base_risk))
        risk_level = "HIGH" if final_risk_score >= 70 else "MEDIUM" if final_risk_score >= 40 else "LOW"
        
        new_risk_data = {
            "risk_score": final_risk_score,
            "risk_level": risk_level,
            "calculation_method": "FALLBACK"
        }
        
        result = archive_and_update_risk_data(user_id, new_risk_data, trigger_source)
        logger.info(f"Fallback risk update completed for {user_id}: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Risk score update failed for {user_id}: {e}")
        return {"success": False, "error": str(e)}

@shared_task
def process_simulation_completion(user_id, simulation_id, simulation_result):
    """
    Process simulation completion and trigger risk update
    
    Args:
        user_id: User who completed simulation
        simulation_id: Simulation ID
        simulation_result: Simulation performance data
    """
    try:
        logger.info(f"Processing simulation completion: {simulation_id} for user {user_id}")
        
        # Add simulation_id to result data
        simulation_result['simulation_id'] = simulation_id
        
        # Trigger risk score update
        result = update_user_risk_score.delay(user_id, "SIMULATION", simulation_result)
        
        return {
            "success": True,
            "user_id": user_id,
            "simulation_id": simulation_id,
            "task_id": result.id,
            "message": "Risk update task queued"
        }
        
    except Exception as e:
        logger.error(f"Simulation completion processing failed: {e}")
        return {"success": False, "error": str(e)}