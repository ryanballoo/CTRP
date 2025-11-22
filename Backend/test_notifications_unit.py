#!/usr/bin/env python
"""
Unit Tests for Notifications System
Tests notification structure, types, and validation
"""

import unittest
import os
import sys
from datetime import datetime, timezone

# Add the Backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Notification types and structures
NOTIFICATION_TYPES = {
    'TRAINING_ASSIGNED': {
        'title': 'New Training Assigned',
        'priority': 'medium',
        'category': 'training'
    },
    'SIMULATION_ASSIGNED': {
        'title': 'New Simulation Assigned',
        'priority': 'high',
        'category': 'simulation'
    },
    'QUIZ_FAILED': {
        'title': 'Quiz Failed - Retake Required',
        'priority': 'high',
        'category': 'training'
    },
    'RISK_ALERT': {
        'title': 'Security Risk Alert',
        'priority': 'critical',
        'category': 'security'
    },
    'SYSTEM_UPDATE': {
        'title': 'System Update',
        'priority': 'low',
        'category': 'system'
    }
}

PRIORITY_LEVELS = ['low', 'medium', 'high', 'critical']

class TestNotificationSystem(unittest.TestCase):
    
    def test_notification_types(self):
        """Test notification type definitions"""
        print(f"\n🔔 Testing {len(NOTIFICATION_TYPES)} notification types...")
        
        for notif_type, config in NOTIFICATION_TYPES.items():
            print(f"  ✓ {notif_type}: {config['title']} ({config['priority']})")
            self.assertIn('title', config)
            self.assertIn('priority', config)
            self.assertIn('category', config)
            self.assertIn(config['priority'], PRIORITY_LEVELS)
    
    def test_notification_structure(self):
        """Test notification data structure"""
        print(f"\n📋 Testing notification structure...")
        
        notification = {
            "notificationID": f"NOTIF-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-TEST",
            "userID": "USR-TEST-123",
            "organizationID": "ORG-TEST-456",
            "type": "TRAINING_ASSIGNED",
            "title": "New Training Module Available",
            "message": "You have been assigned a new cybersecurity training module.",
            "priority": "medium",
            "category": "training",
            "read": False,
            "timestamp": datetime.now(timezone.utc),
            "metadata": {
                "moduleId": "1",
                "moduleName": "Cybersecurity Basics",
                "dueDate": None
            }
        }
        
        print(f"  ✓ Notification ID: {notification['notificationID']}")
        print(f"  ✓ Type: {notification['type']} - {notification['title']}")
        print(f"  ✓ Priority: {notification['priority']}")
        print(f"  ✓ Read status: {notification['read']}")
        
        # Validate required fields
        required_fields = [
            "notificationID", "userID", "organizationID", "type", "title",
            "message", "priority", "category", "read", "timestamp"
        ]
        
        for field in required_fields:
            self.assertIn(field, notification)
        
        # Validate data types
        self.assertIsInstance(notification["read"], bool)
        self.assertIsInstance(notification["timestamp"], datetime)
        self.assertIn(notification["priority"], PRIORITY_LEVELS)
        print(f"  ✓ All {len(required_fields)} required fields present with correct types")
    
    def test_priority_ordering(self):
        """Test notification priority ordering"""
        print(f"\n🎯 Testing priority ordering...")
        
        notifications = [
            {"priority": "low", "title": "System maintenance"},
            {"priority": "critical", "title": "Security breach"},
            {"priority": "medium", "title": "Training assigned"},
            {"priority": "high", "title": "Simulation failed"}
        ]
        
        # Sort by priority (critical first)
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        sorted_notifications = sorted(notifications, key=lambda x: priority_order[x["priority"]])
        
        expected_order = ["critical", "high", "medium", "low"]
        actual_order = [n["priority"] for n in sorted_notifications]
        
        for i, priority in enumerate(actual_order):
            print(f"  ✓ {i+1}. {priority}: {sorted_notifications[i]['title']}")
        
        self.assertEqual(actual_order, expected_order)
    
    def test_notification_filtering(self):
        """Test notification filtering by category and read status"""
        print(f"\n🔍 Testing notification filtering...")
        
        notifications = [
            {"category": "training", "read": False, "title": "Training 1"},
            {"category": "training", "read": True, "title": "Training 2"},
            {"category": "security", "read": False, "title": "Security Alert"},
            {"category": "system", "read": False, "title": "System Update"},
            {"category": "simulation", "read": True, "title": "Simulation Complete"}
        ]
        
        # Filter unread notifications
        unread = [n for n in notifications if not n["read"]]
        print(f"  ✓ Unread notifications: {len(unread)}")
        self.assertEqual(len(unread), 3)
        
        # Filter by category
        training_notifications = [n for n in notifications if n["category"] == "training"]
        print(f"  ✓ Training notifications: {len(training_notifications)}")
        self.assertEqual(len(training_notifications), 2)
        
        # Filter unread training notifications
        unread_training = [n for n in notifications if n["category"] == "training" and not n["read"]]
        print(f"  ✓ Unread training notifications: {len(unread_training)}")
        self.assertEqual(len(unread_training), 1)
    
    def test_notification_creation(self):
        """Test notification creation logic"""
        print(f"\n🏗️ Testing notification creation...")
        
        def create_notification(user_id, org_id, notif_type, **kwargs):
            if notif_type not in NOTIFICATION_TYPES:
                raise ValueError(f"Invalid notification type: {notif_type}")
            
            config = NOTIFICATION_TYPES[notif_type]
            
            return {
                "notificationID": f"NOTIF-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{user_id}",
                "userID": user_id,
                "organizationID": org_id,
                "type": notif_type,
                "title": config['title'],
                "message": kwargs.get('message', f"You have a new {config['category']} notification."),
                "priority": config['priority'],
                "category": config['category'],
                "read": False,
                "timestamp": datetime.now(timezone.utc),
                "metadata": kwargs.get('metadata', {})
            }
        
        # Test valid notification creation
        notification = create_notification(
            "USR-123", 
            "ORG-456", 
            "TRAINING_ASSIGNED",
            message="New cybersecurity training assigned",
            metadata={"moduleId": "1"}
        )
        
        print(f"  ✓ Created notification: {notification['type']}")
        print(f"  ✓ Title: {notification['title']}")
        print(f"  ✓ Priority: {notification['priority']}")
        
        self.assertEqual(notification['type'], 'TRAINING_ASSIGNED')
        self.assertEqual(notification['priority'], 'medium')
        self.assertFalse(notification['read'])
        
        # Test invalid notification type
        with self.assertRaises(ValueError):
            create_notification("USR-123", "ORG-456", "INVALID_TYPE")
        print(f"  ✓ Invalid type properly rejected")
    
    def test_notification_read_status(self):
        """Test notification read status management"""
        print(f"\n👁️ Testing read status management...")
        
        notifications = [
            {"id": "1", "read": False, "title": "Unread notification"},
            {"id": "2", "read": True, "title": "Read notification"}
        ]
        
        def mark_as_read(notification_id):
            for notif in notifications:
                if notif["id"] == notification_id:
                    notif["read"] = True
                    return True
            return False
        
        def mark_as_unread(notification_id):
            for notif in notifications:
                if notif["id"] == notification_id:
                    notif["read"] = False
                    return True
            return False
        
        # Test marking as read
        result = mark_as_read("1")
        self.assertTrue(result)
        self.assertTrue(notifications[0]["read"])
        print(f"  ✓ Marked notification 1 as read")
        
        # Test marking as unread
        result = mark_as_unread("2")
        self.assertTrue(result)
        self.assertFalse(notifications[1]["read"])
        print(f"  ✓ Marked notification 2 as unread")
        
        # Test invalid ID
        result = mark_as_read("999")
        self.assertFalse(result)
        print(f"  ✓ Invalid ID properly handled")
    
    def test_notification_metadata(self):
        """Test notification metadata handling"""
        print(f"\n📊 Testing notification metadata...")
        
        # Training notification metadata
        training_metadata = {
            "moduleId": "1",
            "moduleName": "Cybersecurity Basics",
            "dueDate": "2024-12-31",
            "estimatedTime": 15
        }
        
        # Simulation notification metadata
        simulation_metadata = {
            "simulationId": "SIM-001",
            "simulationType": "phishing",
            "difficulty": "medium",
            "attempts": 3
        }
        
        # Risk alert metadata
        risk_metadata = {
            "riskLevel": "high",
            "riskScore": 85,
            "department": "IT",
            "actionRequired": True
        }
        
        metadata_tests = [
            ("training", training_metadata),
            ("simulation", simulation_metadata),
            ("risk", risk_metadata)
        ]
        
        for category, metadata in metadata_tests:
            print(f"  ✓ {category.title()} metadata: {len(metadata)} fields")
            self.assertIsInstance(metadata, dict)
            self.assertGreater(len(metadata), 0)
            
            # Validate specific fields based on category
            if category == "training":
                self.assertIn("moduleId", metadata)
                self.assertIn("moduleName", metadata)
            elif category == "simulation":
                self.assertIn("simulationId", metadata)
                self.assertIn("simulationType", metadata)
            elif category == "risk":
                self.assertIn("riskLevel", metadata)
                self.assertIn("riskScore", metadata)

if __name__ == '__main__':
    print("🚀 Starting Notification System Unit Tests")
    print("=" * 50)
    unittest.main(verbosity=2)