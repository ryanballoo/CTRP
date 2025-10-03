#Date started: 09/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Activity logs model for MongoDB Database to track user activity/suspicious activity for accountability purposes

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
collectionName = "activity_logs"

#INITIALIZATION 
def init_activity_logs_collection() -> None:
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema":{
                "bsonType": "object",
                "required": ["logID", "method", "ipAddress", "timestamp", "endpoint"],
                "properties":{
                    "logID":  {"bsonType": "string", "description": "Unique log ID"},
                    "userID": {"bsonType": ["string", "null"], "description": "Optional User ID"},
                    "method": {"bsonType": "string", "description": "HTTP method (GET, POST, PUT DELETE)"},
                    "ipAddress": {"bsonType": "array", "description": "Source IP address"},
                    "timestamp": {"bsonType": "date", "description": "Time of HTTPS request"},
                    "endpoint": {"bsonType": "string", "description": "URL or API Path accessed"},
             
                    },
                    "additionalProperties": False,
                }
            }
        db.create_collection(collectionName, validator=validator)
        print("Activity logs collection created with validator")

#meaningful indexes 
logs = db[collectionName]
logs.create_index("logID", unique=True, name="ix_logID")
logs.create_index("userID", name="ix_userID")
logs.create_index("timestamp", name="ix_timestamp")

#-----CRUD OPERATIONS-----

#Create a new activity log
def create_log(
    logID: str, 
    method: str, 
    ipAddress: str,
    endpoint: str, 
    timestamp: datetime,
    userID: Optional[str] = None) -> str:
 
    logDoc = {
        "logID": logID,
        "userID": userID,
        "method": method,
        "ipAddress": ipAddress,
        "timestamp": timestamp,
        "endpoint": endpoint
        }
    result = db[collectionName].insert_one(logDoc)
    return str(result.inserted_id)

#----READ Functions----

#retrieve logs by userID
def get_logs_by_user(userID: str) -> List[Dict[str, Any]]:
    return db[collectionName].find_one({"userID": userID}, {"_id": 0})

#retrieve logs by endpoint
def get_logs_by_endpoint(endpoint: str) -> List[Dict[str, Any]]:
    return list(db[collectionName].find({"endpoint": endpoint}, {"_id": 0}))

#----Delete A Log-----
def delete_log(logID: str) -> bool:
    res = db[collectionName].delete_one({"logID": logID})
    return res.deleted_count > 0

#run for demo:
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")

    init_activity_logs_collection()
    print("Activity logs collection ready")

    #demo insert
    try:
        demoID = create_log(
            logID="LOG-001", 
            userID="USR-001",
            method="POST",
            ipAddress="192.168.1.15",
            endpoint="/api/simulations/assign",
            timestamp=datetime.utcnow()
        )
        print("Inserted demo activity log:", demoID)
    except Exception as e:
        print("Insert skipped:", e)


__all__ = ["logs", "create_log"]




