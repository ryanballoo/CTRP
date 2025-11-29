#!/usr/bin/env python
"""
Fix module data by clearing and reseeding with correct format
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models.mongoConnection import db

# Clear existing quiz results
print("Clearing existing quiz results...")
result = db["quiz_results"].delete_many({"organizationID": "ORG-542ABC3460"})
print(f"Deleted {result.deleted_count} existing quiz results")

# Run the updated seeding script
print("Running updated seeding script...")
exec(open('seed_module_performance.py').read())