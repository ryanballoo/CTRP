#!/usr/bin/env python
"""
Fix training labels by setting is_high_risk based on risk_level.
"""

import importlib.util
import os
import sys

# Load mongoConnection.py
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__),
                                         "database", "models", "mongoConnection.py"))
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule
spec.loader.exec_module(mongoModule)
db = mongoModule.db
collection = db["users"]

# Update is_high_risk based on risk_level
result = collection.update_many(
    {"organizationID": "ORG-9E12E50C0B", "role": "EMPLOYEE"},
    [{"$set": {"is_high_risk": {"$cond": [{"$eq": ["$risk_level", "HIGH"]}, 1, 0]}}}]
)

print(f"Updated {result.modified_count} employees with proper is_high_risk labels")

# Check distribution
high_risk_count = collection.count_documents({"organizationID": "ORG-9E12E50C0B", "role": "EMPLOYEE", "is_high_risk": 1})
total_count = collection.count_documents({"organizationID": "ORG-9E12E50C0B", "role": "EMPLOYEE"})

print(f"High risk employees: {high_risk_count}/{total_count} ({high_risk_count/total_count*100:.1f}%)")