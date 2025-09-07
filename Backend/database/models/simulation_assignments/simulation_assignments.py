#Date started: 06/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Simulation Assignments Model for MongoDB Database 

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
collectionName = "simulation_assignments"

#enum for status 
validStatus = ["SCHEDULED", "COMPLETED", "EXPIRED"]

#INITIALIZATION 
def init_simulation_assignments_collection() -> None:
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema":{
                "bsonType": "object",
                "required": ["simulationID", "targetUsers", "createdBy", "launchTime", "status"],
                "properties":{
                    "simulationID":  {"bsonType": "string", "description": "ID of simulation"},
                    "targetUsers": {"bsonType": "array", "items": {"bsonType": "string"}, "description": "List of userIDs being assigned"},
                    "createdBy": {"bsonType": "string", "description": "Who created the assignment"},
                    "launchTime": {"bsonType": "date", "description": "When the simulation was sent or scheduled for"},
                    "status": {"enum": validStatus, "description": "Scheduled, Completed or Expired"}
                    },
                    "additionalProperties": False,
                }
            }
        db.create_collection(collectionName, validator=validator)

#meaningful indexes 
coll = db[collectionName]
coll.create_index("simulationID", name="ix_simulationID")
coll.create_index("status", name="ix_status")
coll.create_index("launchTime", name="ix_launchTime")

#-----CRUD OPERATIONS-----

#Create a new assignment 
def create_assignment(simulationID: str, targetUsers: List[str], createdBy: str, 
                      launchTime: datetime, status: str = "SCHEDULED") -> str:
    if status not in validStatus:
        raise ValueError(f"Status must be one of {validStatus}")

    assignmentDoc = {
        "simulationID": simulationID,
        "targetUsers": targetUsers,
        "createdBy": createdBy,
        "launchTime": launchTime,
        "status": status
        }
    result = db[collectionName].insert_one(assignmentDoc)
    return str(result.inserted_id)

#----READ Functions----

#retrieve by simulationID
def get_assignments_by_simulation(simulationID: str) -> List[Dict[str, Any]]:
    return list(db[collectionName].find({"simulationID": simulationID}, {"_id": 0}))

#retrieve all assignments 
def get_all_assignments() -> List[Dict[str, Any]]:
    return list(db[collectionName].find({}, {"_id": 0}))

#----Update----
def update_assignment_status(simulationID: str, newStatus: str) -> bool:
    if newStatus not in validStatus:
        raise ValueError(f"Status must be one of {validStatus}")
    res = db[collectionName].update_one(
        {"simulationID": simulationID},
        {"$set": {"status": newStatus}}
        )
    return res.modified_count == 1

#----Delete An Assignment-----
def delete_assignment(simulationID: str) -> bool:
    res = db[collectionName].delete_one({"simulationID": simulationID})
    return res.deleted_count == 1

#run for demo:
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")

    init_simulation_assignments_collection()
    print("simulation_assignments collection ready with validator and indexes")

    try:
        #example launch 30 days from now
        future_time = datetime.utcnow() + timedelta(days=30)
        demoID = create_assignment(
            simulationID="SIM-001",
            targetUsers=["alicesmith@gmail.com", "janedoe@gmail.com"],
            createdBy="admin@gmail.com",
            launchTime=future_time,
            status="SCHEDULED"
            )
        print("Inserted demo assignment:", demoID)

    except Exception as e:
        print("Insert skipped:", e)
