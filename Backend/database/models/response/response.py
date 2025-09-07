#Date started: 07/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Simulation Response Types Model for MongoDB Database 

import importlib.util
import sys 
import os
from datetime import datetime, timedelta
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
collectionName = "responses"

validActions = ["CLICKED", "IGNORED", "ENTERED_CREDENTIALS"]

#INITIALIZATION 
def init_responses_collection() -> None:
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema":{
                "bsonType": "object",
                "required": ["responseID", "action"],
                "properties":{
                    "responseID":  {"bsonType": "string", "description": "Unique response ID"},
                    "action": {"enum": validActions, "description": "Action taken by user"}
             
                    },
                    "additionalProperties": False,
                }
            }
        db.create_collection(collectionName, validator=validator)

#meaningful indexes 
responses = db[collectionName]
responses.create_index("responseID", unique=True, name="ix_responseID")
responses.create_index("action", name="ix_action")

#-----CRUD OPERATIONS-----

#Create a new response 
def create_response(responseID: str, action: str) -> str:
    if action not in validActions:
        raise ValueError(f"Actions must be one of {validActions}")

    responseDoc = {
        "responseID": responseID,
        "action": action
        }
    result = db[collectionName].insert_one(responseDoc)
    return str(result.inserted_id)

#----READ Functions----

#retrieve one response by responseID
def get_response_by_ID(responseID: str) -> Optional[Dict[str, Any]]:
    return db[collectionName].find_one({"simulationID": responseID}, {"_id": 0})

#retrieve all assignments 
def get_all_responses() -> List[dict]:
    return list(db[collectionName].find({}, {"_id": 0}))

#----Update----
def update_response_action(responseID: str, newAction: str) -> bool:
    if newAction not in validActions:
        raise ValueError(f"Action must be one of {validActions}")
    res = db[collectionName].update_one(
        {"responseID": responseID},
        {"$set": {"action": newAction}}
        )
    return res.modified_count == 1

#----Delete An Assignment-----
def delete_response(responseID: str) -> bool:
    res = db[collectionName].delete_one({"responseID": responseID})
    return res.deleted_count > 0

#run for demo:
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")

    init_responses_collection()
    print("Responses collection ready with validator and indexes")

    #demo insert
    try:
        demoID = create_response("RESP-001", "CLICKED")
        print("Inserted demo response:", demoID)
    except Exception as e:
        print("Insert skipped:", e)



