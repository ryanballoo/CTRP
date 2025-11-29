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
collectionName = "users"

#enumerations 
validRoles = ["EMPLOYEE", "MANAGER", "SECURITYADMIN"]
validStatus = ["ACTIVE", "INACTIVE", "DISABLED"]

#initialization 
def init_users_collection() -> None:
    """
    Creates the users collection with a JSON Schema validator if it does not exist and ensures useful indexes.
    """
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema":{
                "bsonType": "object",
                "required": ["userID", "email", "username", "passwordHash", "role", "status", "individualRisk"],
                "properties":{
                    "userID":  {"bsonType": "string", "description": "App-level unique user ID"},
                    "email": {"bsonType": "string", "pattern": r"^[^@\s]+@[^@\s]+\.[^@\s]+$"},
                    "username": {"bsonType": "string", "description": "Unique username for login"},
                    "passwordHash": {"bsonType": "string", "description": "Hashed password (e.g, PBKDF2/BCrypt/Argon2)"},
                    "role": {"enum": validRoles},
                    "department": {"bsonType": "string"},
                    "firstName": {"bsonType": "string", "description": "User's first name"},
                    "lastName": {"bsonType": "string", "description": "User's last name"},
                    "status": {"enum": validStatus},
                    "lastLogin": {"bsonType": ["date", "null"]},
                    "accountCreation": {"bsonType": "date"},
                    "individualRisk": {"bsonType": "double"},
                    "organizationID": {"bsonType": ["string", "null"], "description": "Organization ID linking admin users to their organization"},
                    "createdByAdmin": {"bsonType": ["string", "null"], "description": "Admin userID who created this employee account"}
                    },
                    "additionalProperties": False,
                }
            }
        db.create_collection(collectionName, validator=validator)

# Lazy initialization of collection and indexes to avoid import-time database access
def get_users_collection():
    """Get the users collection with proper initialization"""
    if db is None:
        raise RuntimeError("Database connection not available")
    
    collection = db[collectionName]
    
    # Only create indexes if not in test mode and not already created
    if not hasattr(get_users_collection, '_indexes_created'):
        try:
            collection.create_index("userID", unique=True, name="ux_userID")
            collection.create_index("email", unique=True, name="ux_email")
            
            # Create username index with special handling for existing null values
            try:
                collection.create_index("username", unique=True, name="ux_username")
            except Exception as e:
                if "E11000" in str(e) and "username: null" in str(e):
                    # Handle existing users with null usernames
                    print("Found existing users with null usernames, updating them...")
                    
                    # Update existing users with null usernames to have unique temporary usernames
                    existing_users = list(collection.find({"username": {"$in": [None, ""]}}))
                    for i, user in enumerate(existing_users):
                        temp_username = f"temp_user_{user.get('userID', i)}"
                        collection.update_one(
                            {"_id": user["_id"]}, 
                            {"$set": {"username": temp_username.lower()}}
                        )
                    
                    # Now create the index
                    collection.create_index("username", unique=True, name="ux_username")
                    print(f"Updated {len(existing_users)} users and created username index")
                else:
                    raise e
            
            collection.create_index("department", name="ix_department")
            collection.create_index("role", name="ix_role")
            collection.create_index("status", name="ix_status")
            
            get_users_collection._indexes_created = True
        except Exception as e:
            # In test mode or if indexes fail, continue without them
            pass
    
    return collection

#----CRUD OPERATIONS----

#Create A New Function 
def create_user(
    userID: str,
    email: str,
    passwordHash: str,
    role: str,
    department: str,
    firstName: str = "",
    lastName: str = "",
    username: str = "", 
    status: str = "ACTIVE",
    individualRisk: float = 0,
    organizationID: str = None,
    createdByAdmin: str = None
  ) -> str:
    """
    Insert a new user - The user ID is returned 
    
    Args:
        firstName: User's first name
        lastName: User's last name
        All other existing parameters remain the same
    """
    if role not in validRoles:
        raise ValueError()
    if status not in validStatus:
        raise ValueError()

    now = datetime.utcnow()
    userDoc = {
        "userID": userID,
        "email": email.lower().strip(),
        "username": username.lower().strip(),
        "passwordHash": passwordHash,
        "role": role,
        "department": department,
        "firstName": firstName.strip(),
        "lastName": lastName.strip(),
        "status": status,
        "lastLogin": None,
        "accountCreation": now,
        "individualRisk": individualRisk,
        "organizationID": organizationID,
        "createdByAdmin": createdByAdmin
        }
    result = get_users_collection().insert_one(userDoc)
    return str(result.inserted_id)

#----DATA RETRIEVAL(READ) FUNCTIONS----
def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    return get_users_collection().find_one({"email": email.lower().strip()})

#retrieve a single user by their userID
def get_user_by_userID(userID: str) -> Optional[Dict[str, Any]]:
    return get_users_collection().find_one({"userID": userID})

# Alias for compatibility
def get_user_by_id(userID: str) -> Optional[Dict[str, Any]]:
    return get_user_by_userID(userID)

#retrieve a single user by their username
def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    return get_users_collection().find_one({"username": username.lower().strip()})

#function to retrieve all users in the collection 
def get_all_users() -> List[dict]:
    return list(get_users_collection().find({}, {"_id": 0}))

#function to list by department
def list_by_department(department: str):
    return list(get_users_collection().find({"department": department}))

#----UPDATE FUNCTIONS----
def update_lastLogin(userID: str) -> bool:
    res = get_users_collection().update_one(
        {"userID": userID},
        {"$set": {"lastLogin": datetime.utcnow()}}
        )
    return res.modified_count == 1

def set_status(userID: str, status: str) -> bool:
    if status not in validStatus:
        raise ValueError(f"Status must be one of {validStatus}")
    res = get_users_collection().update_one(
        {"userID": userID},
        {"$set": {"status": status}}
        )
    return res.modified_count == 1

def update_user_risk_score(userID: str, risk_score: float) -> bool:
    """
    Update user's risk score in the database
    
    Args:
        userID: The user's unique ID
        risk_score: New risk score value (0-10)
    
    Returns:
        True if update was successful
    """
    # Clamp risk score to valid range (0-100 scale)
    risk_score = max(0.0, min(100.0, float(risk_score)))
    
    res = get_users_collection().update_one(
        {"userID": userID},
        {
            "$set": {
                "risk_score": int(risk_score),  # Use lowercase underscore field (0-100 scale)
                "risk_updated_at": datetime.utcnow().isoformat()
            }
        }
    )
    return res.modified_count == 1

#upsert(update + insert) the user 
def upsert_user_by_userID(userID: str, payload: Dict[str, Any]) -> bool:
    """
    Update or insert helper 
    """
    payload = {**payload}
    res = get_users_collection().update_one(
        {"userID": userID},
        {"$set": payload},
        upsert=True
        )
    return (res.modified_count == 1) or (res.upserted_id is not None)

#update the fields for a user by userID, and returns True if the document was successfully updated
def update_user(userID: str, update_fields: dict) -> bool:
    result = get_users_collection().update_one(
        {"userID": userID},
        {"$set": update_fields}
        )
    return result.modified_count > 0 

#-----DELETE FUNCTION-----
def delete_user(userID: str) -> bool:
    result = get_users_collection().delete_one({"userID": userID})
    return result.deleted_count > 0

# Additional utility methods for organization and department management
def getUsersByOrganization(organizationID: str) -> List[Dict[str, Any]]:
    """Get all users in a specific organization"""
    collection = get_users_collection()
    return list(collection.find({"organizationID": organizationID}, {"_id": 0}))

def getUserByID(userID: str) -> Optional[Dict[str, Any]]:
    """Alias for get_user_by_userID for backward compatibility"""
    return get_user_by_userID(userID)

def get_users_by_organization(organizationID: str) -> List[Dict[str, Any]]:
    """Get all users in a specific organization"""
    collection = get_users_collection()
    return list(collection.find({"organizationID": organizationID}, {"_id": 0}))

# run the module 
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized.")
    init_users_collection()
    print("Users collection ready with validator and indexes.")

    #demo insert 
    try:
        demo_id = create_user(
            userID="USR-001",
            email="alicesmith@gmail.com",
            passwordHash="bcrypt$2a$12$examplehash",
            role="EMPLOYEE",
            department="Finance",
            status="ACTIVE",
            individualRisk=12.5
            )
        print("Inserted demo user_id:", demo_id)
    except Exception as e:
        print("Insert skipped:", e)
