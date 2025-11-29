#Date started: 28/09/2025
#Last changed: 03/11/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Survey Responses collection to store the answers from the security survey at sign up 

import importlib.util
import sys 
import os
from datetime import datetime
from pymongo.collation import Collation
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
                             "incidentLast12Months", "username", "userID"],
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
                    "username": {"bsonType": "string"},
                    "userID": {"bsonType": "string", "description": "Reference to admin userID users collection"},
                    "organizationID": {"bsonType": ["string", "null"], "description": "Unique organization identifier linking to admin user"}
                },
                  "additionalProperties": False,
                   
                }
            }
        db.create_collection(collectionName, validator=validator)
    

#meaningful indexes 
surveys = db[collectionName]

#Check and drop the existing index on organizationName if it exists
index_info = surveys.index_information()
if "ix_orgName" in index_info:
        surveys.drop_index("ix_orgName")

#Create a case-insensitive index on organizationName
surveys.create_index([("organizationName", "text")], name="ix_orgName_ci")
#surveys.create_index("organizationName", name = "ix_orgName")
surveys.create_index("username", unique=True, name="ix_username")
surveys.create_index("userID", unique=True, name="ix_userID")

#----VALIDATION Functions-----

#check if an organization name already exisst in the survey responses collection
def is_duplicate_organization(organizationName: str) -> bool:
    existing = db[collectionName].find_one({
        "$text": {"$search": f"\"{organizationName}\""}
    })
    return existing is not None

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
    username: str,
    userID: str,
    organizationID: str = None ) -> str:

    #ensure unique organization name
    if is_duplicate_organization(organizationName):
        raise ValueError(f"An organization with the name '{organizationName}' already exists. Please use a unique name.")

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
        "username": username,
        "userID": userID,  #ref to users collection
        "organizationID": organizationID  #unique organization identifier
        }
    result = db[collectionName].insert_one(surveyDoc)
    return str(result.inserted_id)

#----READ Functions----

#retrieve content by userID
def get_survey_by_user(userID: str) -> Optional[Dict[str, Any]]:
    return db[collectionName].find_one({"userID": userID}, {"_id": 0})

#retrieve content by username (for admin signup validation)
def get_survey_by_username(username: str) -> Optional[Dict[str, Any]]:
    return db[collectionName].find_one({"username": username}, {"_id": 0})

#list all surveys
def get_all_surveys() -> List[Dict[str, Any]]:
    return list(db[collectionName].find({}, {"_id": 0}))

#-----UPDATE-----

def update_survey(userID: str, update_fields: Dict[str, Any]) -> bool:
    res = db[collectionName].update_one(
        {"userID": userID},
        {"$set": {**update_fields}},
        )
    return res.modified_count == 1


#----Delete A survery responses-----
def delete_survey(userID: str) -> bool:
    res = db[collectionName].delete_one({"userID": userID})
    return res.deleted_count == 1

#----Bulk Delete Functions for Organization Cleanup-----
def delete_surveys_by_organization(organizationID: str) -> int:
    """Delete all survey responses for a specific organization"""
    try:
        res = db[collectionName].delete_many({"organizationID": organizationID})
        return res.deleted_count
    except Exception as e:
        print(f"Error deleting surveys for organization {organizationID}: {e}")
        return 0

#run for demo:
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")

    init_survey_responses_collection()
    print("Survey Responses collection ready with validator and indexes")

    #demo insert
    try:
        demoID = create_survey_response(
            organizationName="cybernest",
            industryType="Technology",
            numEmployees=180,
            location="Dubai, UAE",
            trainingFrequency="Quarterly",
            dedicatedSecurityTeam="Yes",
            securityTools=["Firewalls", "Antivirus", "SIEM"],
            incidentLast12Months="No",
            username="admin@123.com",
            userID="USR-001" #ref to existing user in users.py
        )
        print("Inserted demo survey response with ID:", demoID)
    except Exception as e:
        print("Insert skipped:", e)


