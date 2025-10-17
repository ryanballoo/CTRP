# Backend/database/models/activity_logs/deletion_audit.py
"""
Deletion Audit Logger for CTRP Platform
Tracks all critical deletion operations for security and compliance
"""

import importlib.util
import sys 
import os
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
import uuid

# Path to mongoConnection.py
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "mongoConnection.py"))

# Load the python module 
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule 
spec.loader.exec_module(mongoModule)

# Get the database object from the mongoConnection code 
db = mongoModule.db 

# Collection name constant 
collectionName = "deletion_audit"

# Valid deletion types
VALID_DELETION_TYPES = ["EMPLOYEE_DELETE", "ADMIN_DELETE", "BULK_DELETE", "ORGANIZATION_DELETE"]

def init_deletion_audit_collection() -> None:
    """
    Creates the deletion_audit collection with a JSON Schema validator if it does not exist.
    """
    if collectionName not in db.list_collection_names():
        validator = {
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["auditID", "adminID", "timestamp", "type"],
                "properties": {
                    "auditID": {"bsonType": "string", "description": "Unique audit log ID"},
                    "adminID": {"bsonType": "string", "description": "Admin user ID who performed the deletion"},
                    "employeeIDs": {
                        "bsonType": "array", 
                        "items": {"bsonType": "string"},
                        "description": "Array of employee IDs that were deleted"
                    },
                    "organizationID": {"bsonType": ["string", "null"], "description": "Organization ID for organization-level deletions"},
                    "timestamp": {"bsonType": "date", "description": "Timestamp of the deletion operation"},
                    "type": {
                        "enum": VALID_DELETION_TYPES,
                        "description": "Type of deletion operation"
                    },
                    "ipAddress": {"bsonType": ["string", "null"], "description": "IP address of the admin"},
                    "userAgent": {"bsonType": ["string", "null"], "description": "User agent string"},
                    "deletedCount": {"bsonType": "int", "description": "Number of records successfully deleted"},
                    "skippedCount": {"bsonType": "int", "description": "Number of records skipped due to validation errors"},
                    "additionalData": {"bsonType": ["object", "null"], "description": "Additional context data"}
                },
                "additionalProperties": False,
            }
        }
        db.create_collection(collectionName, validator=validator)
        print("Deletion audit collection created with validator")

def get_deletion_audit_collection():
    """Get the deletion audit collection with proper initialization"""
    if db is None:
        raise RuntimeError("Database connection not available")
    
    collection = db[collectionName]
    
    # Create indexes for efficient querying
    if not hasattr(get_deletion_audit_collection, '_indexes_created'):
        try:
            collection.create_index("auditID", unique=True, name="ux_auditID")
            collection.create_index("adminID", name="ix_adminID")
            collection.create_index("timestamp", name="ix_timestamp")
            collection.create_index("type", name="ix_type")
            collection.create_index("organizationID", name="ix_organizationID")
            
            get_deletion_audit_collection._indexes_created = True
        except Exception as e:
            print(f"Error creating deletion audit indexes: {e}")
    
    return collection

def log_employee_deletion(
    admin_id: str, 
    employee_ids: List[str], 
    deleted_count: int, 
    skipped_count: int = 0,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    additional_data: Optional[Dict[str, Any]] = None
) -> str:
    """
    Log employee deletion operation for audit purposes
    
    Args:
        admin_id: ID of the admin who performed the deletion
        employee_ids: List of employee IDs that were targeted for deletion
        deleted_count: Number of employees successfully deleted
        skipped_count: Number of employees skipped due to validation errors
        ip_address: IP address of the admin (optional)
        user_agent: User agent string (optional)
        additional_data: Additional context data (optional)
    
    Returns:
        str: The audit ID of the logged operation
    """
    try:
        collection = get_deletion_audit_collection()
        
        audit_id = f"DEL-{uuid.uuid4().hex[:12].upper()}"
        
        audit_record = {
            "auditID": audit_id,
            "adminID": admin_id,
            "employeeIDs": employee_ids,
            "timestamp": datetime.now(timezone.utc),
            "type": "BULK_DELETE" if len(employee_ids) > 1 else "EMPLOYEE_DELETE",
            "ipAddress": ip_address,
            "userAgent": user_agent,
            "deletedCount": deleted_count,
            "skippedCount": skipped_count,
            "additionalData": additional_data or {}
        }
        
        collection.insert_one(audit_record)
        return audit_id
        
    except Exception as e:
        print(f"Error logging employee deletion: {e}")
        # Don't fail the deletion operation due to logging errors
        return f"AUDIT-ERROR-{uuid.uuid4().hex[:8]}"

def log_admin_deletion(
    admin_id: str,
    organization_id: str,
    deleted_counts: Dict[str, int],
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    additional_data: Optional[Dict[str, Any]] = None
) -> str:
    """
    Log admin account and organization deletion operation
    
    Args:
        admin_id: ID of the admin who deleted their account
        organization_id: ID of the organization that was deleted
        deleted_counts: Dictionary with counts of deleted records by type
        ip_address: IP address of the admin (optional)
        user_agent: User agent string (optional)
        additional_data: Additional context data (optional)
    
    Returns:
        str: The audit ID of the logged operation
    """
    try:
        collection = get_deletion_audit_collection()
        
        audit_id = f"ORG-{uuid.uuid4().hex[:12].upper()}"
        
        audit_record = {
            "auditID": audit_id,
            "adminID": admin_id,
            "organizationID": organization_id,
            "timestamp": datetime.now(timezone.utc),
            "type": "ORGANIZATION_DELETE",
            "ipAddress": ip_address,
            "userAgent": user_agent,
            "deletedCount": deleted_counts.get('total', 0),
            "skippedCount": 0,
            "additionalData": {
                "deletedCounts": deleted_counts,
                **(additional_data or {})
            }
        }
        
        collection.insert_one(audit_record)
        return audit_id
        
    except Exception as e:
        print(f"Error logging admin deletion: {e}")
        # Don't fail the deletion operation due to logging errors
        return f"AUDIT-ERROR-{uuid.uuid4().hex[:8]}"

def get_deletion_audit_by_admin(admin_id: str, limit: int = 100) -> List[Dict[str, Any]]:
    """
    Get deletion audit records for a specific admin
    
    Args:
        admin_id: Admin user ID
        limit: Maximum number of records to return
    
    Returns:
        List of audit records
    """
    try:
        collection = get_deletion_audit_collection()
        
        records = collection.find(
            {"adminID": admin_id}
        ).sort("timestamp", -1).limit(limit)
        
        return list(records)
        
    except Exception as e:
        print(f"Error retrieving deletion audit: {e}")
        return []

def get_deletion_audit_by_organization(organization_id: str, limit: int = 100) -> List[Dict[str, Any]]:
    """
    Get deletion audit records for a specific organization
    
    Args:
        organization_id: Organization ID
        limit: Maximum number of records to return
    
    Returns:
        List of audit records
    """
    try:
        collection = get_deletion_audit_collection()
        
        records = collection.find(
            {"organizationID": organization_id}
        ).sort("timestamp", -1).limit(limit)
        
        return list(records)
        
    except Exception as e:
        print(f"Error retrieving organization deletion audit: {e}")
        return []

# Initialize the collection if running as main
if __name__ == "__main__":
    if db is None:
        raise RuntimeError("Mongo Connection not initialized")
    
    init_deletion_audit_collection()
    print("Deletion audit collection initialized successfully")