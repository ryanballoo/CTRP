#Date started: 08/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: User Responses Model for MongoDB Database 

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
collectionName = "user_responses"

validResponses = ["CLICKED", "IGNORED", "ENTERED_CREDENTIALS"]

#INITIALIZATION 
def init_user_responses_collection() -> None:
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema":{
                "bsonType": "object",
                "required": ["responseID", "userID", "siumlationID", "response", "time"],
                "properties":{
                    "responseID":  {"bsonType": "string", "description": "Unique response ID"},
                    "userID": {"bsonType": "string", "description": "ID of the corresponding user"},
                    "simulationID": {"bsonType": "string", "description": "ID of the simulation"},
                    "response": {"enum": validResponses, "description": "Action taken by user"},
                    "time": {"bsonType": "date", "description": "Timestamp of the response"},
                    "ipAddress": {"bsonType": ["string", "null"], "description": "User's IP address (optional)"},
             
                    },
                    "additionalProperties": False,
                }
            }
        db.create_collection(collectionName, validator=validator)

#meaningful indexes 
uresponses = db[collectionName]
uresponses.create_index("responseID", unique=True, name="ux_responseID")
uresponses.create_index("userID", name="ix_userID")
uresponses.create_index("simulationID", name="ix_simulationID")
uresponses.create_index("response", name="ix_response")
uresponses.create_index("time", name="ix_time")

#-----CRUD OPERATIONS-----

#Create a new response 
def create_user_response(responseID: str, userID: str, simulationID: str, response: str, time: datetime, ipAddress: Optional[str] = None) -> str:
    if response not in validResponses:
        raise ValueError(f"Actions must be one of {validResponses}")

    userresponseDoc = {
        "responseID": responseID,
        "userID": userID,
        "simulationID": simulationID,
        "response": response,
        "time": time,
        "ipAddress": ipAddress
        }
    result = db[collectionName].insert_one(userresponseDoc)
    return str(result.inserted_id)

#----READ Functions----

#retrieve one response by responseID
def get_user_response_by_ID(responseID: str) -> Optional[Dict[str, Any]]:
    return db[collectionName].find_one({"responseID": responseID}, {"_id": 0})

#retrieve all responses by user
def get_all_responses_byUser(userID: str) -> List[dict]:
    return list(db[collectionName].find({"userID": userID}, {"_id": 0}))

#retrieve all responses by simulation 
def get_responses_simulation(simulationID: str) -> List[dict]:
    return list(db[collectionName].find({"simulationID": simulationID}, {"_id": 0}))

#----Update----
def update_userResponse(responseID: str, update_fields: dict) -> bool:
    if "response" in update_fields and update_fields["response"] not in validResponses:
        raise ValueError(f"Response must be one of {validResponses}")

    res = db[collectionName].update_one(
        {"responseID": responseID},
        {"$set": update_fields}
     )
    return res.modified_count == 1

#----Delete A User response-----
def delete_userResponse(responseID: str) -> bool:
    res = db[collectionName].delete_one({"responseID": responseID})
    return res.deleted_count > 0

#run for demo:
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")

    init_user_responses_collection()
    print("User responses collection ready with validator and indexes")

    #demo insert
    try:

        #suppose the user responded 2 minutes after the simulation was launched 
        response_time = datetime.utcnow() + timedelta(minutes=2)

        demoID = create_user_response(
            responseID="UR-001", 
            userID="USR-002",
            simulationID="SIM-001",
            response="CLICKED",
            time=response_time,
            ipAddress="192.168.1.10"
         )
        print("Inserted demo user response:", demoID)
    except Exception as e:
        print("Insert skipped:", e)



