#Date started: 09/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Progress model for MongoDB Database to track progress of learning module completion

import importlib.util
import sys
import os
from typing import Optional, Dict, Any, List

# === AES IMPORTS ===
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
collectionName = "progress"

#INITIALIZATION 
def init_progress_collection() -> None:
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["progressID", "userID", "completeModules", "incompleteModules", "status"],
                "properties": {
                    "progressID": {"bsonType": "string", "description": "Unique progress record ID"},
                    "userID": {"bsonType": "string", "description": "ID of the corresponding user"},
                    "completeModules": {
                        "bsonType": "array",
                        "items": {"bsonType": "string"},
                        "description": "List of completed module IDs"
                    },
                    "incompleteModules": {
                        "bsonType": "array",
                        "items": {"bsonType": "string"},
                        "description": "List of incomplete module IDs"
                    },
                    "status": {"bsonType": "bool", "description": "Completion status (True/False)"},
                    "feedback": {"bsonType": ["object", "null"], "description": "Encrypted feedback text"},
                },
                "additionalProperties": False,
            }
        }
        db.create_collection(collectionName, validator=validator)

#meaningful indexes 
progress = db[collectionName]
progress.create_index("progressID", unique=True, name="ix_progressID")
progress.create_index("userID", name="ix_userID")

#-----CRUD OPERATIONS-----

#Create a new progress record 
def create_progress(
    progressID: str,
    userID: str,
    completeModules: List[str],
    incompleteModules: List[str],
    status: bool,
    feedback: Optional[str] = None
) -> str:

    encrypted_feedback = None
    if feedback:
        enc = encrypt(feedback)
        encrypted_feedback = {
            "ciphertext": enc["ciphertext"],
            "nonce": enc["nonce"]
        }

    progressDoc = {
        "progressID": progressID,
        "userID": userID,
        "completeModules": completeModules,
        "incompleteModules": incompleteModules,
        "status": status,
        "feedback": encrypted_feedback
    }
    result = db[collectionName].insert_one(progressDoc)
    return str(result.inserted_id)

#----READ Functions----

#retrieve one record by userID
def get_progress_by_user(userID: str) -> Optional[Dict[str, Any]]:
    record = db[collectionName].find_one({"userID": userID}, {"_id": 0})
    if record and record.get("feedback"):
        try:
            ct = record["feedback"]["ciphertext"]
            nonce = record["feedback"]["nonce"]
            record["feedback"] = decrypt(ct, nonce)
        except Exception:
            record["feedback"] = None
    return record

#retrieve all progress records by progressID
def get_prog_records(progressID: str) -> List[dict]:
    records = list(db[collectionName].find({"progress": progressID}, {"_id": 0}))
    for r in records:
        if r.get("feedback"):
            try:
                ct = r["feedback"]["ciphertext"]
                nonce = r["feedback"]["nonce"]
                r["feedback"] = decrypt(ct, nonce)
            except Exception:
                r["feedback"] = None
    return records

#----Update----
def update_progress(progressID: str, update_fields: Dict[str, Any]) -> bool:
    if "feedback" in update_fields and update_fields["feedback"]:
        enc = encrypt(update_fields["feedback"])
        update_fields["feedback"] = {
            "ciphertext": enc["ciphertext"],
            "nonce": enc["nonce"]
        }

    res = db[collectionName].update_one(
        {"progressID": progressID},
        {"$set": update_fields}
    )
    return res.modified_count > 0

#----Delete A Record-----
def delete_progress(progressID: str) -> bool:
    res = db[collectionName].delete_one({"progressID": progressID})
    return res.deleted_count > 0

#run for demo:
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")

    init_progress_collection()
    print("Progress collection ready")

    try:
        demoID = create_progress(
            progressID="PR-001",
            userID="USR-001",
            completeModules=["MOD-101", "MOD-102"],
            incompleteModules=["MOD-103"],
            status=False,
            feedback="Good progress, needs improvement on phishing awareness"
        )
        print("Inserted demo progress:", demoID)
        print("Decrypted record:", get_progress_by_user("USR-001"))
    except Exception as e:
        print("Insert skipped:", e)
