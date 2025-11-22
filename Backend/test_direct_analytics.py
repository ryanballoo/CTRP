#!/usr/bin/env python3
"""
Direct test of analytics data in database
"""

import os
import sys
import django

# Add the Backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()

from database.models.mongoConnection import db

def test_direct_analytics():
    """Test direct access to analytics data"""
    
    print("Testing direct analytics data access...")
    
    # Check user_analytics collection
    analytics_count = db["user_analytics"].count_documents({})
    print(f"Total analytics records: {analytics_count}")
    
    if analytics_count > 0:
        # Get all analytics records
        analytics = list(db["user_analytics"].find({}))
        print(f"\nFound {len(analytics)} analytics records:")
        
        for record in analytics:
            user_id = record.get('userID')
            org_id = record.get('organizationID')
            sessions = record.get('total_sessions', 0)
            duration = record.get('avg_session_duration', 0)
            consistency = record.get('login_consistency', 0)
            
            print(f"  User: {user_id}")
            print(f"    Org: {org_id}")
            print(f"    Sessions: {sessions}")
            print(f"    Duration: {duration}")
            print(f"    Consistency: {consistency}")
            print()
        
        # Test organization grouping
        orgs = db["user_analytics"].distinct("organizationID")
        print(f"Organizations with analytics: {orgs}")
        
        for org in orgs:
            org_analytics = list(db["user_analytics"].find({"organizationID": org}))
            print(f"\nOrg {org} has {len(org_analytics)} analytics records")
            
            if org_analytics:
                total_sessions = sum(a.get('total_sessions', 0) for a in org_analytics)
                avg_sessions = total_sessions / len(org_analytics)
                active_users = sum(1 for a in org_analytics if a.get('total_sessions', 0) > 0)
                
                print(f"  Total sessions: {total_sessions}")
                print(f"  Average sessions: {avg_sessions:.2f}")
                print(f"  Active users: {active_users}")
    else:
        print("No analytics records found in database")
        
        # Check if we have users
        user_count = db["users"].count_documents({})
        print(f"Total users in database: {user_count}")
        
        if user_count > 0:
            employees = list(db["users"].find({"role": "EMPLOYEE"}))
            print(f"Employees found: {len(employees)}")
            
            for emp in employees[:3]:  # Show first 3
                print(f"  Employee: {emp.get('userID')} - {emp.get('firstName')} {emp.get('lastName')}")

if __name__ == "__main__":
    test_direct_analytics()