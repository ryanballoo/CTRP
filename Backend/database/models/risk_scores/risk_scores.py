#Date started: 10/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Risk scores model for MongoDB Database to track user risk scores
# 🔒 AES-256 Integration:
# This model stores sensitive data (risk scores, department, risk level, etc.)
# and therefore uses AES-256-GCM encryption for secure data storage.

import importlib.util
import sys
import os
from datetime import datetime
from typing import Optional, Dict, Any, List

# Import AES encryption utilities
from Security.encryption.aes_utils import encrypt, decrypt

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

validRiskLevels = ["LOW", "MEDIUM", "HIGH"]

#INITIALIZATION
def init_risk_scores_collection() -> None:
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["riskID", "userID", "simulationID", "department", "score", "riskLevel", "flagged", "updateTime"],
                "properties": {
                    "riskID": {"bsonType": "string", "description": "Unique risk ID"},
                    "userID": {"bsonType": "string"},
                    "simulationID": {"bsonType": "string"},
                    "department": {"bsonType": "string"},
                    "score": {"bsonType": "string", "description": "AES-encrypted risk score"},
                    "riskLevel": {"bsonType": "string", "description": "AES-encrypted risk level"},
                    "flagged": {"bsonType": "string", "description": "AES-encrypted flag status"},
                    "updateTime": {"bsonType": "date"},
                },
                "additionalProperties": False,
            }
        }
        db.create_collection(collectionName, validator=validator)

# Create indexes
try:
    if db is not None:
        risks = db[collectionName]
        risks.create_index("riskID", unique=True, name="ix_riskID")
        risks.create_index("userID", name="ix_userID")
        risks.create_index("simulationID", name="ix_simulationID")
        risks.create_index("updateTime", name="ix_updateTime")
    else:
        risks = None
except Exception as e:
    print(f"Warning: Could not create indexes for risk_scores collection: {e}")
    risks = None


# ----- CRUD OPERATIONS -----

# Create a new risk score record
def create_riskScore(riskID: str, userID: str, simulationID: str,
                     department: str, score: float, riskLevel: str, flagged: bool) -> str:

    if riskLevel not in validRiskLevels:
        raise ValueError(f"Invalid risk level. Must be one of {validRiskLevels}")
    if not (0 <= score <= 100):
        raise ValueError("Score must be between 0 and 100")

    # Encrypt sensitive fields
    enc_score = encrypt(str(score))
    enc_dept = encrypt(department)
    enc_riskLevel = encrypt(riskLevel)
    enc_flagged = encrypt(str(flagged))

    riskDoc = {
        "riskID": riskID,
        "userID": userID,
        "simulationID": simulationID,
        "department": enc_dept,
        "score": enc_score,
        "riskLevel": enc_riskLevel,
        "flagged": enc_flagged,
        "updateTime": datetime.utcnow(),
    }

    try:
        result = db[collectionName].insert_one(riskDoc)
        return str(result.inserted_id)
    except Exception as e:
        print(f"Error creating risk score: {e}")
        return None


# ---- READ Functions ----

def get_risk_by_ID(riskID: str) -> Optional[Dict[str, Any]]:
    try:
        doc = db[collectionName].find_one({"riskID": riskID}, {"_id": 0})
        if not doc:
            return None

        # Decrypt sensitive fields
        doc["score"] = decrypt(doc["score"]["ciphertext"], doc["score"]["nonce"])
        doc["department"] = decrypt(doc["department"]["ciphertext"], doc["department"]["nonce"])
        doc["riskLevel"] = decrypt(doc["riskLevel"]["ciphertext"], doc["riskLevel"]["nonce"])
        doc["flagged"] = decrypt(doc["flagged"]["ciphertext"], doc["flagged"]["nonce"])
        return doc

    except Exception as e:
        print(f"Error retrieving risk by ID: {e}")
        return None


def get_risks_by_user(userID: str) -> List[Dict[str, Any]]:
    try:
        docs = list(db[collectionName].find({"userID": userID}, {"_id": 0}))
        for doc in docs:
            try:
                doc["score"] = decrypt(doc["score"]["ciphertext"], doc["score"]["nonce"])
                doc["department"] = decrypt(doc["department"]["ciphertext"], doc["department"]["nonce"])
                doc["riskLevel"] = decrypt(doc["riskLevel"]["ciphertext"], doc["riskLevel"]["nonce"])
                doc["flagged"] = decrypt(doc["flagged"]["ciphertext"], doc["flagged"]["nonce"])
            except Exception as inner_e:
                print(f"Decryption error: {inner_e}")
        return docs
    except Exception as e:
        print(f"Error retrieving risks by user: {e}")
        return []


# ---- UPDATE ----
def update_risk_score(riskID: str, score: float, simulationID: str,
                      riskLevel: str, flagged: bool) -> bool:

    if riskLevel not in validRiskLevels:
        raise ValueError(f"Invalid risk level. Must be one of {validRiskLevels}")

    # Encrypt updated values
    enc_score = encrypt(str(score))
    enc_riskLevel = encrypt(riskLevel)
    enc_flagged = encrypt(str(flagged))

    try:
        res = db[collectionName].update_one(
            {"riskID": riskID},
            {"$set": {
                "score": enc_score,
                "riskLevel": enc_riskLevel,
                "flagged": enc_flagged,
                "updateTime": datetime.utcnow()
            }}
        )
        return res.modified_count == 1
    except Exception as e:
        print(f"Error updating risk: {e}")
        return False


# ---- DELETE ----
def delete_risk(riskID: str) -> bool:
    try:
        res = db[collectionName].delete_one({"riskID": riskID})
        return res.deleted_count == 1
    except Exception as e:
        print(f"Error deleting risk: {e}")
        return False


# ---- DEMO ----
if __name__ == "__main__":
    init_risk_scores_collection()
    print("Risk scores collection ready with AES-256 encryption enabled.")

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
        print("Inserted demo encrypted record:", demoID)
        doc = get_risk_by_ID("RISK-001")
        print("Decrypted record:", doc)
    except Exception as e:
        print("Insert skipped:", e)
