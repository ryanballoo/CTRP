from database.models.mongoConnection import db
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def update_organization_risk_from_employees(organization_id):
    """
    Calculate average employee risk score and store in organization_risk_scores collection
    """
    try:
        # Get all employees in organization with risk scores
        employees = list(db["users"].find({
            "organizationID": organization_id,
            "role": "EMPLOYEE",
            "risk_score": {"$exists": True}
        }, {"risk_score": 1, "userID": 1}))
        
        if not employees:
            logger.info(f"No employees with risk scores found for org {organization_id}")
            return
        
        # Calculate average risk score
        total_risk = sum(emp.get('risk_score', 0) for emp in employees)
        avg_risk = total_risk / len(employees)
        
        # If average is 0, don't override survey-based risk score
        if avg_risk == 0:
            logger.info(f"Average employee risk is 0 for org {organization_id}, keeping survey-based risk score")
            return
        
        # If average is 0, don't override survey-based risk score
        if avg_risk == 0:
            logger.info(f"Average employee risk is 0 for org {organization_id}, keeping survey-based risk score")
            return
        
        # Determine risk level
        if avg_risk >= 70:
            risk_level = "HIGH"
        elif avg_risk >= 40:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        # Store in organization_risk_scores collection
        org_risk_entry = {
            "organizationID": organization_id,
            "risk_score": round(avg_risk),
            "risk_level": risk_level,
            "assessment_type": "EMPLOYEE_AVERAGE",
            "timestamp": datetime.utcnow(),
            "created_by": "SYSTEM",
            "metadata": {
                "employee_count": len(employees),
                "calculation_method": "average_employee_risk",
                "employee_ids": [emp['userID'] for emp in employees]
            }
        }
        
        result = db["organization_risk_scores"].insert_one(org_risk_entry)
        logger.info(f"Updated org risk score for {organization_id}: {avg_risk:.1f} ({risk_level})")
        return result.inserted_id
        
    except Exception as e:
        logger.error(f"Error updating organization risk score: {e}")
        return None