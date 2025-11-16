#!/usr/bin/env python
import os, sys, django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()

from database.models.mongoConnection import db

# Update notification
result = db['notifications'].update_one(
    {'userID': 'USR-D0C6579F625E'},
    {'$set': {'organizationID': 'ORG-AB0DF98EDA'}}
)
print(f'Updated {result.modified_count} notifications')

# Verify
notifications = list(db['notifications'].find(
    {'userID': 'USR-D0C6579F625E', 'organizationID': 'ORG-AB0DF98EDA'}
))
print(f'Found {len(notifications)} notifications for employee')