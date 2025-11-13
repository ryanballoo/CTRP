#Date started: 05/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Simulations Model for MongoDB Database 

import importlib.util
import sys 
import os
from typing import Optional, Dict, Any, List

#path to mongoConnection.py
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "mongoConnection.py"))

#load the python module 
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule 
spec.loader.exec_module(mongoModule)

#get the database object from the mongoConnection code 
db = getattr(mongoModule, 'db', None)

#collection name constant 
collectionName = "simulations"

#INITIALIZATION 
def init_simulations_collection() -> None:
    if db is None:
        print("Warning: MongoDB connection not available for simulations collection")
        return
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema":{
                "bsonType": "object",
                "required": ["simulationID", "type"],
                "properties":{
                    "simulationID":  {"bsonType": "string", "description": "Unique simulation identifier"},
                    "type": {"bsonType": "string", "description": "Type of simulation (e.g, phishing, fake login page)"},
                    },
                    "additionalProperties": False,
                }
            }
        db.create_collection(collectionName, validator=validator)

#meaningful indexes 
if db is not None:
    sims = db[collectionName]
else:
    print("Warning: Skipping simulations index creation due to missing DB connection")
    sims = None

if sims is not None:
    try:
        # Try to create index with existing name if it exists, or create new one
        existing_indexes = sims.list_indexes()
        index_names = [idx['name'] for idx in existing_indexes]
        
        if "ux_simulationID" not in index_names and "ix_simulationID" not in index_names:
            sims.create_index("simulationID", unique=True, name="ix_simulationID")
        
        if "ix_type" not in index_names:
            sims.create_index("type", name="ix_type")
    except Exception as e:
        print(f"Index creation skipped (likely already exists): {e}")

#CRUD Operations 

#----CREATE----
def createSimulation(simulationID: str, simType: str) -> str:
    if db is None:
        raise RuntimeError("Database connection not available")
    simDoc = {
        "simulationID": simulationID,
        "type": simType,
        }
    result = db[collectionName].insert_one(simDoc)
    return str(result.inserted_id)

#----READ FUNCTIONS-----
def getSimulationByID(simulationID: str) -> Optional[Dict[str, Any]]:
    if db is None:
        raise RuntimeError("Database connection not available")
    return db[collectionName].find_one({"simulationID": simulationID}, {"_id": 0})

def getAllSimulations() -> List[Dict[str, Any]]:
    if db is None:
        raise RuntimeError("Database connection not available")
    return list(db[collectionName].find({}, {"_id": 0}))

#----UPDATE----
def updateSimulation(simulationID: str, updateFields: Dict[str, Any]) -> bool:
    if db is None:
        raise RuntimeError("Database connection not available")
    result = db[collectionName].update_one(
        {"simulationID": simulationID}, {"$set": updateFields}
     )
    return result.modified_count > 0 

#----DELETE----
def deleteSimulation(simulationID: str) -> bool:
    if db is None:
        raise RuntimeError("Database connection not available")
    result = db[collectionName].delete_one({"simulationID": simulationID})
    return result.deleted_count > 0 

#----Bulk Delete Functions for User/Organization Cleanup-----
def delete_simulations_by_user(userID: str) -> int:
    """Delete all simulations for a specific user"""
    if db is None:
        print("Database connection is None, cannot delete simulations by user")
        return 0
    try:
        res = db[collectionName].delete_many({"userID": userID})
        return res.deleted_count
    except Exception as e:
        print(f"Error deleting simulations for user {userID}: {e}")
        return 0

def delete_simulations_by_organization(organizationID: str) -> int:
    """Delete all simulations for a specific organization"""
    if db is None:
        print("Database connection is None, cannot delete simulations by organization")
        return 0
    try:
        res = db[collectionName].delete_many({"organizationID": organizationID})
        return res.deleted_count
    except Exception as e:
        print(f"Error deleting simulations for organization {organizationID}: {e}")
        return 0 

#----Phishing-Specific Helper Functions-----
def get_phishing_simulations_by_organization(organizationID: str) -> List[Dict[str, Any]]:
    """Get all phishing simulations for a specific organization"""
    if db is None:
        raise RuntimeError("Database connection not available")
    return list(db[collectionName].find({
        "type": "phishing",
        "organizationID": organizationID
    }, {"_id": 0}))

def get_approved_phishing_simulations(organizationID: str) -> List[Dict[str, Any]]:
    """Get all approved phishing simulations for an organization"""
    if db is None:
        raise RuntimeError("Database connection not available")
    return list(db[collectionName].find({
        "type": "phishing",
        "organizationID": organizationID,
        "generationData.approved": True
    }, {"_id": 0}))

def update_phishing_approval(simulationID: str, adminUserID: str, approved: bool = True) -> bool:
    """Update phishing email approval status"""
    if db is None:
        raise RuntimeError("Database connection not available")
    from datetime import datetime, timezone
    
    update_fields = {
        "generationData.approved": approved,
        "generationData.approvedBy": adminUserID if approved else None,
        "generationData.approvedAt": datetime.now(timezone.utc).isoformat() if approved else None,
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    
    result = db[collectionName].update_one(
        {
            "simulationID": simulationID,
            "type": "phishing"
        },
        {"$set": update_fields}
    )
    return result.modified_count > 0

def update_simulation_status(simulationID: str, status: str) -> bool:
    """Update simulation status (DRAFT, ACTIVE, COMPLETED)"""
    if db is None:
        raise RuntimeError("Database connection not available")
    from datetime import datetime, timezone
    
    valid_statuses = ["DRAFT", "ACTIVE", "COMPLETED"]
    if status not in valid_statuses:
        raise ValueError(f"Invalid status. Must be one of: {valid_statuses}")
    
    update_fields = {
        "status": status,
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    
    result = db[collectionName].update_one(
        {"simulationID": simulationID},
        {"$set": update_fields}
    )
    return result.modified_count > 0

def update_simulation_metadata(simulationID: str, metadata: Dict[str, Any]) -> bool:
    """Update simulation metadata (urgency_level, etc.)"""
    if db is None:
        raise RuntimeError("Database connection not available")
    from datetime import datetime, timezone
    
    update_fields = {
        "metadata": metadata,
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    
    result = db[collectionName].update_one(
        {"simulationID": simulationID},
        {"$set": update_fields}
    )
    return result.modified_count > 0

def save_simulation_as_draft(simulationID: str, generated_content: Dict[str, Any], 
                           target_users: List[str] = None, target_departments: List[str] = None,
                           urgency_level: str = "medium") -> bool:
    """Save simulation as draft with generated content and targeting info"""
    if db is None:
        raise RuntimeError("Database connection not available")
    from datetime import datetime, timezone
    
    update_fields = {
        "status": "DRAFT",
        "generatedContent": generated_content,
        "targetUsers": target_users or [],
        "targetDepartments": target_departments or [],
        "metadata": {
            "urgency_level": urgency_level,
            "sanitized": True,
            "created_as_draft": True
        },
        "generationData.approved": False,
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    
    result = db[collectionName].update_one(
        {"simulationID": simulationID},
        {"$set": update_fields}
    )
    return result.modified_count > 0

def get_simulations_by_status(organizationID: str, status: str) -> List[Dict[str, Any]]:
    """Get simulations by status for an organization"""
    if db is None:
        raise RuntimeError("Database connection not available")
    
    return list(db[collectionName].find({
        "organizationID": organizationID,
        "status": status
    }, {"_id": 0}))

def count_phishing_simulations_by_status(organizationID: str) -> Dict[str, int]:
    """Count phishing simulations by approval status for an organization"""
    if db is None:
        raise RuntimeError("Database connection not available")
    
    pipeline = [
        {"$match": {"type": "phishing", "organizationID": organizationID}},
        {
            "$group": {
                "_id": "$generationData.approved",
                "count": {"$sum": 1}
            }
        }
    ]
    
    results = list(db[collectionName].aggregate(pipeline))
    counts = {"approved": 0, "pending": 0, "total": 0}
    
    for result in results:
        if result["_id"] is True:
            counts["approved"] = result["count"]
        else:
            counts["pending"] = result["count"]
    
    counts["total"] = counts["approved"] + counts["pending"]
    return counts

def mark_simulation_as_sent(simulationID: str, adminUserID: str) -> bool:
    """Mark a phishing simulation as 'Sent' with timestamp"""
    if db is None:
        raise RuntimeError("Database connection not available")
    from datetime import datetime, timezone
    
    # First check if simulation exists and is approved
    simulation = getSimulationByID(simulationID)
    if not simulation:
        raise ValueError(f"Simulation {simulationID} not found")
    
    if simulation.get("type") != "phishing":
        raise ValueError(f"Only phishing simulations can be marked as sent")
    
    if not simulation.get("generationData", {}).get("approved", False):
        raise ValueError(f"Simulation {simulationID} must be approved before marking as sent")
    
    update_fields = {
        "generationData.sent": True,  # Boolean flag for sent status
        "generationData.status": "sent",  # Status string
        "generationData.sentBy": adminUserID,
        "generationData.sentAt": datetime.now(timezone.utc).isoformat(),
        "sent": True,  # Also set top-level sent flag
        "sentAt": datetime.now(timezone.utc).isoformat(),
        "sentBy": adminUserID,
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    
    result = db[collectionName].update_one(
        {
            "simulationID": simulationID,
            "type": "phishing"
        },
        {"$set": update_fields}
    )
    return result.modified_count > 0

def get_simulations_by_sent_status(organizationID: str, include_sent: bool = True) -> List[Dict[str, Any]]:
    """Get simulations by sent status for an organization"""
    if db is None:
        raise RuntimeError("Database connection not available")
    
    query = {
        "type": "phishing",
        "organizationID": organizationID
    }
    
    if include_sent:
        query["generationData.status"] = "sent"
    else:
        query["generationData.status"] = {"$ne": "sent"}
    
    return list(db[collectionName].find(query, {"_id": 0}))

def count_phishing_simulations_by_status_enhanced(organizationID: str) -> Dict[str, int]:
    """Count phishing simulations by approval and sent status for an organization"""
    if db is None:
        raise RuntimeError("Database connection not available")
    
    # Get all phishing simulations for the organization
    simulations = list(db[collectionName].find(
        {"type": "phishing", "organizationID": organizationID}
    ))
    
    counts = {"pending_approval": 0, "approved": 0, "sent": 0, "total": 0}
    
    for sim in simulations:
        gen_data = sim.get("generationData", {})
        
        # Check for sent status (either top-level or generationData)
        if (sim.get("sent", False) or 
            gen_data.get("sent", False) or 
            gen_data.get("status") == "sent"):
            counts["sent"] += 1
        elif gen_data.get("approved", False):
            counts["approved"] += 1
        else:
            counts["pending_approval"] += 1
    
    counts["total"] = len(simulations)
    return counts

#run for testing 
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("MongoDB connection not initialized")
    init_simulations_collection()
    print("Simulations collection ready with validator and indexes.")

    try:
        demoID = createSimulation("SIM-001", "Phishing")
        print("Inserted demo simulation:", demoID)
    except Exception as e:
        print("Insert skipped:", e)



