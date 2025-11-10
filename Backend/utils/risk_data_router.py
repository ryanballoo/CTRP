"""
Risk Data Router - Handles data flow when new risk data arrives
"""
import datetime
from database.models.mongoConnection import db
from database.models.risk_scores import risk_scores as risk_repo
import logging

logger = logging.getLogger(__name__)

def archive_and_update_risk_data(user_id, new_risk_data, trigger_source="SYSTEM"):
    """
    Archive current risk data and update with new data
    """
    try:
        users_collection = db['users']
        current_user = users_collection.find_one({"userID": user_id})
        if not current_user:
            return {"success": False, "error": "User not found"}
        
        # Archive current risk data
        if current_user.get('risk_score') is not None:
            archive_id = f"ARCH-{user_id}-{int(datetime.datetime.utcnow().timestamp())}"
            risk_repo.create_risk_score(
                riskID=archive_id,
                userID=user_id,
                simulationID=trigger_source,
                department=current_user.get('department', 'Unknown'),
                score=current_user.get('risk_score', 0),
                riskLevel=current_user.get('risk_level', 'LOW'),
                flagged=current_user.get('risk_level') == 'HIGH'
            )
        
        # Update user with new risk data
        update_data = {
            "risk_score": new_risk_data.get('risk_score'),
            "risk_level": new_risk_data.get('risk_level'),
            "last_risk_update": datetime.datetime.utcnow(),
            "risk_update_source": trigger_source
        }
        
        result = users_collection.update_one(
            {"userID": user_id},
            {"$set": update_data}
        )
        
        return {"success": result.modified_count > 0, "user_id": user_id}
        
    except Exception as e:
        logger.error(f"Risk data routing failed: {e}")
        return {"success": False, "error": str(e)}

def process_simulation_result(user_id, simulation_result):
    """
    Process simulation result and update risk data
    """
    try:
        passed = simulation_result.get('passed', False)
        score = simulation_result.get('score', 0)
        
        base_risk = 50
        if not passed:
            base_risk += 20
        if score < 60:
            base_risk += 15
        
        final_risk_score = max(0, min(100, base_risk))
        risk_level = "HIGH" if final_risk_score >= 70 else "MEDIUM" if final_risk_score >= 40 else "LOW"
        
        new_risk_data = {
            "risk_score": final_risk_score,
            "risk_level": risk_level
        }
        
        return archive_and_update_risk_data(user_id, new_risk_data, "SIMULATION")
        
    except Exception as e:
        logger.error(f"Simulation processing failed: {e}")
        return {"success": False, "error": str(e)}

def process_ml_prediction(user_id, ml_prediction):
    """
    Process ML prediction and update risk data
    """
    try:
        new_risk_data = {
            "risk_score": round(ml_prediction.get('risk_score', 0) * 100),
            "risk_level": ml_prediction.get('risk_level', 'LOW')
        }
        
        return archive_and_update_risk_data(user_id, new_risk_data, "ML_PREDICTION")
        
    except Exception as e:
        logger.error(f"ML prediction processing failed: {e}")
        return {"success": False, "error": str(e)}