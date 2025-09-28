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

#Create a new survey response 
def create_survey_response(
    organizationName: str,
    industryType: str,
    numEmployees: str,
    location: str,
    trainingFrequency: str,
    dedicatedSecurityTeam: str,
    securityTools: List[str],
    incidentLast12Months: str,
    adminName: str,
    adminEmail: str,
    username: str,
    password: str ) -> str:

    if dedicatedSecurityTeam not in securityTeam:
        raise ValueError("dedicatedSecurityTeam must be Yes, No or Outsourced")
    if incidentLast12Months not in yesNo:
        raise ValueError("incidentLast12Months must be Yes or No")
    if not all(tool in securityTools for tool in securityTools):
        raise ValueError(f"Security Tools must be chosen from {securityTools}")

    surveyDoc = {
        "organizationName": organizationName,
        "industryType": industryType,
        "numEmployees": numEmployees,
        "location": location,
        "trainingFrequency": trainingFrequency,
        "dedicatedSecurityTeam": dedicatedSecurityTeam,
        "securityTools": securityTools,
        "incidentLast12Months": incidentLast12Months,
        "adminName": adminName,
        "adminEmail": adminEmail,
        "username": username,
        "password": password,
        "createdAt": datetime.utcnow(),
        }
    result = db[collectionName].insert_one(surveyDoc)
    return str(result.inserted_id)

#----READ Functions----

#retrieve content by adminEmail
def get_survey_by_email(adminEmail: str) -> Optional[Dict[str, Any]]:
    return db[collectionName].find_one({"adminEmail": adminEmail}, {"_id": 0})

#list all surveys
def get_all_surveys() -> List[Dict[str, Any]]:
    return list(db[collectionName].find({}, {"_id": 0}))

#-----UPDATE-----

def update_survey(adminEmail: str, update_fields: Dict[str, Any]) -> bool:
    res = db[collectionName].update_one(
        {"adminEmail": adminEmail},
        {"$set": {**update_fields, "createdAt": datetime.utcnow()}},
        )
    return res.modified_count == 1


#----Delete A survery responses-----
def delete_survey(adminEmail: str) -> bool:
    res = db[collectionName].delete_one({"adminEmail": adminEmail})
    return res.deleted_count == 1

#run for demo:
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")

    init_survey_responses_collection()
    print("Survery Responses collection ready with validator and indexes")

    #demo insert
    try:
        demoID = create_survey_response(
            organizationName="CyberNest",
            industryType="Technology",
            numEmployees=180,
            location="Dubai, UAE",
            trainingFrequency="Quarterly",
            dedicatedSecurityTeam="Yes",
            securityTools=["Firewalls", "Antivirus", "SIEM"],
            incidentLast12Months="No",
            adminName="Jane Doe",
            adminEmail="admin@123.com",
            username="admin@123.com",
            password="StrongPass123"
        )
        print("Inserted demo survey response with ID:", demoID)
    except Exception as e:
        print("Insert skipped:", e)


