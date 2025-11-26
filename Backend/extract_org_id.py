#!/usr/bin/env python
"""
Extract organization ID for waiz@ctrp.com
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models.users import users as user_repo
from database.models.survey_responses import survey_responses as survey_repo

def extract_org_id(email):
    try:
        # Get user by email
        user = user_repo.get_user_by_email(email)
        if not user:
            print(f"User not found: {email}")
            return None
        
        print(f"User found: {user.get('userID')} - {user.get('email')}")
        print(f"Role: {user.get('role')}")
        
        # Check organizationID in user record
        org_id = user.get('organizationID')
        if org_id:
            print(f"Organization ID (from user): {org_id}")
            return org_id
        
        # Fallback: check survey responses
        user_id = user.get('userID')
        survey = survey_repo.get_survey_by_user(user_id)
        if survey:
            org_id = survey.get('organizationID')
            if org_id:
                print(f"Organization ID (from survey): {org_id}")
                return org_id
            else:
                print(f"Organization name: {survey.get('organizationName')}")
        
        print("No organization ID found")
        return None
        
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    email = "waiz@ctrp.com"
    org_id = extract_org_id(email)
    print(f"\nResult: {org_id}")