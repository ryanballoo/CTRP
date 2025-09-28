#Date started: 28/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Survey Responses collection to store the answers from the security survey at sign up 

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
collectionName = "survey_responses"

#enumerations 
yesNo = ["Yes", "No"]
securityTools = ["Firewalls", "Antivirus", "SIEM", "Endpoint Security", "Other"]
securityTeam = ["Yes", "No", "Outsourced"]

#INITIALIZATION 
def init_survey_responses_collection() -> None:
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema":{
                "bsonType": "object",
                "required": ["organizationName", "industryType", "numEmployees", "location", 
                             "trainingFrequency", "dedicatedSecurityTeam", "securityTools",
                             "incidentLast12Months", "adminName", "adminEmail", "username", "password"],
                "properties":{
                    "organizationName": {"bsonType": "string", "description": "Name of the organization"},
                    "industryType": {"bsonType": "string", "description": "Type of industry"},
                    "numEmployees": {"bsonType": "int", "description": "Number of employees"},
                    "location": {"bsonType": "string", "description": "Location or region"},
                    "trainingFrequency": {"bsonType": "string", "description": "Frequency of employee training"},
                    "dedicatedSecurityTeam": {"enum": securityTeam},
                    "securityTools": {
                        "bsonType": "array",
                        "items": {"enum": securityTools},
                        "description": "Security tools in use"
                        },
                    "incidentLast12Months": {"enum": yesNo},
                    "adminName": {"bsonType": "string"},
                    "adminEmail": {"bsonType": "string"},
                    "username": {"bsonType": "string"},  
                    "password": {"bsonType": "string"}, #must be hashed before storing 
                    "createdAt": {"bsonType": "date"}
                },
                  "additionalProperties": False,
                   
                }
            }
        db.create_collection(collectionName, validator=validator)
    

#meaningful indexes 
surveys = db[collectionName]
surveys.create_index("organizationName", name = "ix_orgName")
surveys.create_index("adminEmail", unique=True, name="ix_adminEmail")
surveys.create_index("username", name="ix_username")

#-----CRUD OPERATIONS-----

#Create a new content record 
def create_content(
    contentID: str, 
    type: str, 
    uploadedBy: str,
    filePath: Optional[str] = None, ) -> str:

    if type not in validTypes:
        raise ValueError(f"Invalid type. Must be one of {validTypes}")
 
    contentDoc = {
        "contentID": contentID,
        "type": type,
        "filePath": filePath,
        "uploadedBy": uploadedBy,
        }
    result = db[collectionName].insert_one(contentDoc)
    return str(result.inserted_id)

#----READ Functions----

#retrieve content by contentID
def get_content_by_ID(contentID: str) -> Optional[Dict[str, Any]]:
    return db[collectionName].find_one({"contentID": contentID}, {"_id": 0})

#retrieve all content
def get_all_content() -> List[Dict[str, Any]]:
    return list(db[collectionName].find({}, {"_id": 0}))

#retrieve content by type 
def list_by_type(type: str) -> List[Dict[str, Any]]:
    if type not in validTypes:
        raise ValueError(f"Invalid type. Must be one of {validTypes}")
    return list(db[collectionName].find({"type": type}, {"_id": 0}))

#-----UPDATE-----

def update_content(contentID: str, update_fields: Dict[str, Any]) -> bool:
    res = db[collectionName].update_one(
        {"contentID": contentID},
        {"$set": {**update_fields}},
        )
    return res.modified_count == 1


#----Delete Content-----
def delete_content(contentID: str) -> bool:
    res = db[collectionName].delete_one({"contentID": contentID})
    return res.deleted_count == 1

#run for demo:
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")

    init_content_library_collection()
    print("Content library collection ready with validator and indexes")

    #demo insert
    try:
        demoID = create_content(
            contentID="CNT-001", 
            type="VIDEO",
            uploadedBy="ADMIN-001",
            filePath = "https://storage.example.com/training/video1.mp4"
        )
        print("Inserted demo content with ID:", demoID)
    except Exception as e:
        print("Insert skipped:", e)


