#!/usr/bin/env python3
"""
Seed Analytics Data Script
==========================

Populates user analytics data for testing the UserAnalyticsWidget and Modal.
Creates realistic analytics data for employees only (excludes security admins).
"""

import os
import sys
import django
from datetime import datetime, timedelta
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Backend.settings')
django.setup()

from database.models.users import users as user_repo
from database.models.user_analytics import user_analytics as analytics_repo

def seed_analytics_data():
    """Seed analytics data for all employees in the system"""
    print("🌱 Seeding analytics data...")
    
    # Get all users
    all_users = user_repo.get_all_users()
    employees = [u for u in all_users if u.get('role') == 'EMPLOYEE']
    
    print(f"Found {len(employees)} employees to seed analytics for")
    
    seeded_count = 0
    
    for user in employees:
        user_id = user['userID']
        organization_id = user.get('organizationID')
        
        if not organization_id:
            print(f"⚠️  Skipping {user_id} - no organizationID")
            continue
        
        # Generate realistic analytics data
        total_sessions = random.randint(5, 25)
        avg_session_duration = round(random.uniform(8.0, 35.0), 1)
        login_consistency = round(random.uniform(0.3, 1.0), 2)
        click_through_rate = random.randint(15, 85)
        avg_response_time = round(random.uniform(1.5, 8.0), 1)
        avg_sessions_per_week = round(total_sessions / 4.0, 1)  # Assuming 4 weeks of data
        
        analytics_data = {
            'total_sessions': total_sessions,
            'avg_session_duration': avg_session_duration,
            'total_session_duration': total_sessions * avg_session_duration,
            'login_consistency': login_consistency,
            'click_through_rate': click_through_rate,
            'avg_response_time': avg_response_time,
            'avg_sessions_per_week': avg_sessions_per_week,
            'last_login': datetime.utcnow() - timedelta(days=random.randint(0, 7)),
            'last_updated': datetime.utcnow()
        }
        
        # Create analytics record
        success = analytics_repo.create_or_update_analytics(user_id, organization_id, analytics_data)
        
        if success:
            seeded_count += 1
            print(f"✅ Seeded analytics for {user_id} ({user.get('firstName', '')} {user.get('lastName', '')})")
        else:
            print(f"❌ Failed to seed analytics for {user_id}")
    
    print(f"\n🎉 Successfully seeded analytics data for {seeded_count}/{len(employees)} employees")

def update_user_documents():
    """Update user documents with analytics fields for fallback"""
    print("\n📝 Updating user documents with analytics fields...")
    
    all_users = user_repo.get_all_users()
    employees = [u for u in all_users if u.get('role') == 'EMPLOYEE']
    
    updated_count = 0
    
    for user in employees:
        user_id = user['userID']
        
        # Generate analytics fields for user document
        update_fields = {
            'total_sessions': random.randint(3, 20),
            'avg_session_duration': round(random.uniform(5.0, 30.0), 1),
            'login_consistency': round(random.uniform(0.2, 0.9), 2),
            'click_through_rate': random.randint(10, 75),
            'avg_response_time': round(random.uniform(1.0, 6.0), 1),
            'avg_sessions_per_week': round(random.uniform(1.0, 5.0), 1)
        }
        
        success = user_repo.update_user(user_id, update_fields)
        
        if success:
            updated_count += 1
            print(f"✅ Updated user document for {user_id}")
        else:
            print(f"❌ Failed to update user document for {user_id}")
    
    print(f"\n🎉 Successfully updated {updated_count}/{len(employees)} user documents")

if __name__ == "__main__":
    print("🚀 Starting analytics data seeding process...\n")
    
    try:
        # Seed analytics collection
        seed_analytics_data()
        
        # Update user documents as fallback
        update_user_documents()
        
        print("\n✨ Analytics data seeding completed successfully!")
        
    except Exception as e:
        print(f"\n💥 Error during seeding: {e}")
        sys.exit(1)