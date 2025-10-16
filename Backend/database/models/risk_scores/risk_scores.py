#Date started: 10/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Risk scores model for MongoDB Database to track user risk scores

import importlib.util
import sys 
import os
from datetime import datetime
from typing import Optional, Dict, Any, List

#path to mongoConnection.py
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "mongoConnection.py"))

#load the python module 
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule 
spec.loader.exec_module(mongoModule)

#get the database object from the mongoConnection code 
db = mongoModule.db 

#collection name constant 
collectionName = "risk_scores"

#enumerations 
validRiskLevels = ["LOW", "MEDIUM", "HIGH"]

#INITIALIZATION 
def init_risk_scores_collection() -> None:
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema":{
                "bsonType": "object",
                "required": ["riskID", "userID", "simulationID", "department", "score", "riskLevel", "flagged", "updateTime"],
                "properties":{
                    "riskID":  {"bsonType": "string", "description": "Unique risk ID"},
                    "userID": {"bsonType": "string"},
                    "simulationID": {"bsonType": "string"},
                    "department": {"bsonType": "string"},
                    "score": {
                        "bsonType": "double", 
                        "minimum": 0,
                        "maximum" : 100,
                        "description": "Risk score between 0 and 100"
                        },
                    "riskLevel": {"enum": validRiskLevels},
                    "flagged": {"bsonType": "bool"},
                    "updateTime": {"bsonType": "date"},
             
                    },
                    "additionalProperties": False,
                }
            }
        db.create_collection(collectionName, validator=validator)
    

#meaningful indexes 
try:
    if db is not None:
        risks = db[collectionName]
        risks.create_index("riskID", unique=True, name="ix_riskID")
        risks.create_index("userID", name="ix_userID")
        risks.create_index("simulationID", name="ix_simulationID")
        risks.create_index("department", name="ix_department")
        risks.create_index("updateTime", name="ix_updateTime")  # Added for performance on time-based queries
    else:
        risks = None
except Exception as e:
    print(f"Warning: Could not create indexes for risk_scores collection: {e}")
    risks = None

#-----CRUD OPERATIONS-----

#Create a new risk score record
def create_riskScore(
    riskID: str, 
    userID: str, 
    simulationID: str,
    department: str,
    score: float, 
    riskLevel: str,
    flagged: bool, ) -> str:

    if riskLevel not in validRiskLevels:
        raise ValueError(f"Invalid risk level. Must be one of {validRiskLevels}")
    if not (0 <= score <= 100):
        raise ValueError("Score must be between 0 and 100")
 
    riskDoc = {
        "riskID": riskID,
        "userID": userID,
        "simulationID": simulationID,
        "department": department,
        "score": score,
        "riskLevel": riskLevel,
        "flagged": flagged,
        "updateTime": datetime.utcnow(),
        }
    if db is None:
        print("Database connection is None, cannot create risk")
        return None
    try:
        result = db[collectionName].insert_one(riskDoc)
        return str(result.inserted_id)
    except Exception as e:
        print(f"Error creating risk score: {e}")
        return None

#----READ Functions----

#retrieve risk by riskID
def get_risk_by_ID(riskID: str) -> Optional[Dict[str, Any]]:
    if db is None:
        print("Database connection is None, cannot retrieve risk")
        return None
    try:
        return db[collectionName].find_one({"riskID": riskID}, {"_id": 0})
    except Exception as e:
        print(f"Error retrieving risk by ID: {e}")
        return None

#retrieve risks for a user
def get_risks_by_user(userID: str) -> List[Dict[str, Any]]:
    if db is None:
        print("Database connection is None, cannot retrieve risks")
        return []
    try:
        return list(db[collectionName].find({"userID": userID}, {"_id": 0}))
    except Exception as e:
        print(f"Error retrieving risks by user: {e}")
        return []

#-----UPDATE-----
#update risk score 
def update_risk_score(riskID: str, score: float, simulationID: str, riskLevel: str, flagged: bool) -> bool:
    if riskLevel not in validRiskLevels:
        raise ValueError(f"Invalid risk level. Must be one of {validRiskLevels}")
    if db is None:
        print("Database connection is None, cannot update risk")
        return False
    try:
        res = db[collectionName].update_one(
            {"riskID": riskID},
            {"$set": {"score": score, "simulationID": simulationID, "riskLevel": riskLevel, "flagged": flagged, "updateTime": datetime.utcnow()}},
            )
        return res.modified_count == 1
    except Exception as e:
        print(f"Error updating risk: {e}")
        return False


#----Delete A Risk record-----
def delete_risk(riskID: str) -> bool:
    if db is None:
        print("Database connection is None, cannot delete risk")
        return False
    try:
        res = db[collectionName].delete_one({"riskID": riskID})
        return res.deleted_count == 1
    except Exception as e:
        print(f"Error deleting risk: {e}")
        return False

#----Bulk Delete Functions for User/Organization Cleanup-----
def delete_risks_by_user(userID: str) -> int:
    """Delete all risk scores for a specific user"""
    if db is None:
        print("Database connection is None, cannot delete risks by user")
        return 0
    try:
        res = db[collectionName].delete_many({"userID": userID})
        return res.deleted_count
    except Exception as e:
        print(f"Error deleting risks for user {userID}: {e}")
        return 0

def delete_risks_by_organization(organizationID: str) -> int:
    """Delete all risk scores for a specific organization"""
    if db is None:
        print("Database connection is None, cannot delete risks by organization")
        return 0
    try:
        res = db[collectionName].delete_many({"organizationID": organizationID})
        return res.deleted_count
    except Exception as e:
        print(f"Error deleting risks for organization {organizationID}: {e}")
        return 0

# Helper function for consistent naming with API usage
def create_risk_score(riskID: str, userID: str, simulationID: str, department: str, score: float, riskLevel: str, flagged: bool) -> str:
    """Alias for create_riskScore with consistent snake_case naming"""
    return create_riskScore(riskID, userID, simulationID, department, score, riskLevel, flagged)

#run for demo:
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")

    init_risk_scores_collection()
    print("Risk scores collection ready with validator and indexes")

    #demo insert
    try:
        demoID = create_riskScore(
            riskID="RISK-001", 
            userID="USR-001",
            simulationID="SIM-001",
            department="Finance",
            score=78.5,
            riskLevel="HIGH",
            flagged=True,
        )
        print("Inserted demo risk record with ID:", demoID)
    except Exception as e:
        print("Insert skipped:", e)
