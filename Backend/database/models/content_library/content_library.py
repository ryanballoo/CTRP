#Date started: 10/09/2025
#Author: Gamuchirai Sambaza
#Student Number : 21698787
#Purpose: Content library model for MongoDB Database to track the type of learning modules for users 

import importlib.util
import sys
import os
from datetime import datetime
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
collectionName = "content_library"

#enumerations 
validTypes = ["VIDEO", "PDF", "OTHER"]

#INITIALIZATION 
def init_content_library_collection() -> None:
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["contentID", "type", "uploadedBy"],
                "properties": {
                    "contentID":  {"bsonType": "string", "description": "Unique learning content ID"},
                    "type": {"enum": validTypes},
                    "filePath": {"bsonType": ["string", "null"], "description": "Encrypted file path"},
                    "uploadedBy": {"bsonType": "string", "description": "Uploader name"},
                },
                "additionalProperties": False,
            }
        }
        db.create_collection(collectionName, validator=validator)
    

#meaningful indexes 
content = db[collectionName]
content.create_index("contentID", unique=True, name="ix_contentID")
content.create_index("type", name="ix_type")
content.create_index("uploadedBy", name="ix_uploadedBy")

#-----CRUD OPERATIONS-----

#Create a new content record 
def create_content(
    contentID: str, 
    type: str, 
    uploadedBy: str,
    filePath: Optional[str] = None,
) -> str:
    if type not in validTypes:
        raise ValueError(f"Invalid type. Must be one of {validTypes}")
 
    encrypted_path = None
    if filePath:
        enc = encrypt(filePath)
        encrypted_path = {
            "ciphertext": enc["ciphertext"],
            "nonce": enc["nonce"]
        }

    contentDoc = {
        "contentID": contentID,
        "type": type,
        "filePath": encrypted_path,
        "uploadedBy": uploadedBy,
    }
    result = db[collectionName].insert_one(contentDoc)
    return str(result.inserted_id)

#----READ Functions----

#retrieve content by contentID
def get_content_by_ID(contentID: str) -> Optional[Dict[str, Any]]:
    record = db[collectionName].find_one({"contentID": contentID}, {"_id": 0})
    if record and record.get("filePath"):
        try:
            ct = record["filePath"]["ciphertext"]
            nonce = record["filePath"]["nonce"]
            record["filePath"] = decrypt(ct, nonce)
        except Exception:
            record["filePath"] = None  # fallback if decryption fails
    return record

#retrieve all content
def get_all_content() -> List[Dict[str, Any]]:
    records = list(db[collectionName].find({}, {"_id": 0}))
    for r in records:
        if r.get("filePath"):
            try:
                ct = r["filePath"]["ciphertext"]
                nonce = r["filePath"]["nonce"]
                r["filePath"] = decrypt(ct, nonce)
            except Exception:
                r["filePath"] = None
    return records

#retrieve content by type 
def list_by_type(type: str) -> List[Dict[str, Any]]:
    if type not in validTypes:
        raise ValueError(f"Invalid type. Must be one of {validTypes}")
    records = list(db[collectionName].find({"type": type}, {"_id": 0}))
    for r in records:
        if r.get("filePath"):
            try:
                ct = r["filePath"]["ciphertext"]
                nonce = r["filePath"]["nonce"]
                r["filePath"] = decrypt(ct, nonce)
            except Exception:
                r["filePath"] = None
    return records

#-----UPDATE-----
def update_content(contentID: str, update_fields: Dict[str, Any]) -> bool:
    if "filePath" in update_fields and update_fields["filePath"]:
        enc = encrypt(update_fields["filePath"])
        update_fields["filePath"] = {
            "ciphertext": enc["ciphertext"],
            "nonce": enc["nonce"]
        }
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

    try:
        demoID = create_content(
            contentID="CNT-001",
            type="VIDEO",
            uploadedBy="ADMIN-001",
            filePath="https://storage.example.com/training/video1.mp4"
        )
        print("Inserted demo content with ID:", demoID)
        print("Decrypted check:", get_content_by_ID("CNT-001"))
    except Exception as e:
        print("Insert skipped:", e)
