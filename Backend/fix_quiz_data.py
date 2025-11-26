#!/usr/bin/env python
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models.mongoConnection import db

# Clear and reseed with correct data
db["quiz_results"].delete_many({"organizationID": "ORG-542ABC3460"})

# Run seeding script
exec(open('seed_module_performance.py').read())