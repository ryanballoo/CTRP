# Backend/database/models/email_tracking/email_tracking.py
from datetime import datetime
from typing import List, Dict, Optional, Any
import uuid
from database.models.mongoConnection import get_db

class EmailTrackingMongo:
    """
    MongoDB-based Email Tracking System
    Replaces Django EmailTracking model with enhanced MongoDB implementation
    """
    
    def __init__(self):
        self.db = get_db()
        self.collection = self.db.email_tracking_enhanced

    def create_tracking_record(self, simulation_data: Dict) -> str:
        """
        Create a new email tracking record in MongoDB
        
        Args:
            simulation_data: Dictionary containing simulation and user data
            
        Returns:
            str: The tracking_id of the created record
        """
        tracking_id = str(uuid.uuid4())
        
        # Get user details from users collection
        user_data = self.db.users.find_one({"userID": simulation_data.get("user_id")})
        
        tracking_record = {
            "tracking_id": tracking_id,
            "simulation_id": simulation_data.get("simulation_id"),
            "user_id": simulation_data.get("user_id"),
            "email_address": simulation_data.get("email_address"),
            
            # Employee information (from user lookup or provided)
            "employee": {
                "id": user_data.get("userID") if user_data else simulation_data.get("employee_id", ""),
                "name": user_data.get("firstName", "") + " " + user_data.get("lastName", "") if user_data else simulation_data.get("employee_name", ""),
                "department": user_data.get("department") if user_data else simulation_data.get("employee_department", ""),
                "job_title": user_data.get("jobTitle", "") if user_data else simulation_data.get("employee_job_title", ""),
                "organization_id": user_data.get("organizationID") if user_data else simulation_data.get("organization_id", ""),
                "manager_email": simulation_data.get("employee_manager_email", "")
            },
            
            # Email metadata
            "email_metadata": {
                "subject": simulation_data.get("subject", ""),
                "template_type": simulation_data.get("template_type", "corporate_urgent"),
                "sender_profile": simulation_data.get("sender_profile", "corporate_generic"),
                "sent_at": datetime.utcnow()
            },
            
            # Tracking events as array (more flexible than boolean flags)
            "events": [
                {
                    "type": "sent",
                    "timestamp": datetime.utcnow(),
                    "metadata": {
                        "template_type": simulation_data.get("template_type"),
                        "sender_profile": simulation_data.get("sender_profile")
                    }
                }
            ],
            
            # Analytics data (computed from events)
            "analytics": {
                "is_opened": False,
                "is_clicked": False,
                "is_forwarded": False,
                "is_printed": False,
                "open_count": 0,
                "click_count": 0,
                "forward_count": 0,
                "print_count": 0,
                "time_to_first_open_seconds": None,
                "time_to_first_click_seconds": None,
                "total_engagement_time_seconds": 0,
                "first_opened_at": None,
                "last_opened_at": None,
                "first_clicked_at": None,
                "last_clicked_at": None
            },
            
            # Risk assessment data
            "risk_data": {
                "initial_risk_score": user_data.get("risk_score", 0) if user_data else 0,
                "risk_score_updated": False,
                "risk_impact_calculated": False,
                "behavior_score": 0,
                "should_trigger_risk_update": False
            },
            
            # Device/Browser tracking
            "device_info": {
                "user_agent": "",
                "device_type": "",
                "browser": "",
                "operating_system": "",
                "ip_address": "",
                "country": "",
                "city": "",
                "timezone": ""
            },
            
            # Timestamps
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = self.collection.insert_one(tracking_record)
        return tracking_id

    def record_event(self, tracking_id: str, event_type: str, metadata: Dict = None) -> bool:
        """
        Record a tracking event (open, click, forward, etc.)
        
        Args:
            tracking_id: The tracking ID
            event_type: Type of event (opened, clicked, forwarded, printed)
            metadata: Additional event metadata
            
        Returns:
            bool: Success status
        """
        try:
            current_time = datetime.utcnow()
            
            # Create event record
            event = {
                "type": event_type,
                "timestamp": current_time,
                "metadata": metadata or {}
            }
            
            # Find the tracking record
            tracking_record = self.collection.find_one({"tracking_id": tracking_id})
            if not tracking_record:
                return False
            
            # Update analytics based on event type
            analytics_update = {"updated_at": current_time}
            
            if event_type == "opened":
                analytics_update.update({
                    "analytics.is_opened": True,
                    "analytics.open_count": tracking_record["analytics"]["open_count"] + 1,
                    "analytics.last_opened_at": current_time
                })
                
                # Set first opened time if not set
                if not tracking_record["analytics"]["first_opened_at"]:
                    analytics_update["analytics.first_opened_at"] = current_time
                    
                    # Calculate time to first open
                    sent_time = tracking_record["email_metadata"]["sent_at"]
                    time_diff = (current_time - sent_time).total_seconds()
                    analytics_update["analytics.time_to_first_open_seconds"] = time_diff
            
            elif event_type == "clicked":
                analytics_update.update({
                    "analytics.is_clicked": True,
                    "analytics.click_count": tracking_record["analytics"]["click_count"] + 1,
                    "analytics.last_clicked_at": current_time
                })
                
                # Set first clicked time if not set
                if not tracking_record["analytics"]["first_clicked_at"]:
                    analytics_update["analytics.first_clicked_at"] = current_time
                    
                    # Calculate time to first click
                    sent_time = tracking_record["email_metadata"]["sent_at"]
                    time_diff = (current_time - sent_time).total_seconds()
                    analytics_update["analytics.time_to_first_click_seconds"] = time_diff
                    
                # Mark for risk update if clicked quickly (< 5 minutes)
                if time_diff < 300:  # 5 minutes
                    analytics_update["risk_data.should_trigger_risk_update"] = True
            
            elif event_type == "forwarded":
                analytics_update.update({
                    "analytics.is_forwarded": True,
                    "analytics.forward_count": tracking_record["analytics"]["forward_count"] + 1
                })
            
            elif event_type == "printed":
                analytics_update.update({
                    "analytics.is_printed": True,
                    "analytics.print_count": tracking_record["analytics"]["print_count"] + 1
                })
            
            # Update the document
            self.collection.update_one(
                {"tracking_id": tracking_id},
                {
                    "$push": {"events": event},
                    "$set": analytics_update
                }
            )
            
            return True
            
        except Exception as e:
            print(f"Error recording event: {e}")
            return False

    def get_tracking_record(self, tracking_id: str) -> Optional[Dict]:
        """Get a tracking record by tracking_id"""
        return self.collection.find_one({"tracking_id": tracking_id})

    def get_organization_analytics(self, organization_id: str) -> Dict:
        """
        Get comprehensive organization analytics using MongoDB aggregation pipeline
        Much faster than Django + MongoDB hybrid queries
        """
        try:
            pipeline = [
                # Match organization
                {"$match": {"organization_id": organization_id}},
                
                # Group by department for department analytics
                {
                    "$group": {
                        "_id": "$name",  # Group by employee name since we don't have department in tracking yet
                        "total_sent": {"$sum": 1},
                        "opened": {"$sum": {"$cond": [{"$eq": ["$is_opened", True]}, 1, 0]}},
                        "clicked": {"$sum": {"$cond": [{"$eq": ["$is_clicked", True]}, 1, 0]}},
                        "employees": {"$addToSet": "$user_id"}
                    }
                },
                
                # Calculate rates
                {
                    "$project": {
                        "department": "$_id",
                        "total_sent": 1,
                        "opened": 1,
                        "clicked": 1,
                        "employee_count": {"$size": "$employees"},
                        "open_rate": {"$cond": [{"$gt": ["$total_sent", 0]}, {"$divide": ["$opened", "$total_sent"]}, 0]},
                        "click_rate": {"$cond": [{"$gt": ["$total_sent", 0]}, {"$divide": ["$clicked", "$total_sent"]}, 0]}
                    }
                }
            ]
            
            department_results = list(self.collection.aggregate(pipeline))
            
            # Get overall organization stats
            org_pipeline = [
                {"$match": {"organization_id": organization_id}},
                {
                    "$group": {
                        "_id": None,
                        "total_emails_sent": {"$sum": 1},
                        "emails_opened": {"$sum": {"$cond": [{"$eq": ["$is_opened", True]}, 1, 0]}},
                        "emails_clicked": {"$sum": {"$cond": [{"$eq": ["$is_clicked", True]}, 1, 0]}},
                        "total_employees": {"$addToSet": "$user_id"}
                    }
                },
                {
                    "$project": {
                        "total_emails_sent": 1,
                        "emails_opened": 1,
                        "emails_clicked": 1,
                        "total_employees": {"$size": "$total_employees"},
                        "open_rate": {"$cond": [{"$gt": ["$total_emails_sent", 0]}, {"$multiply": [{"$divide": ["$emails_opened", "$total_emails_sent"]}, 100]}, 0]},
                        "click_rate": {"$cond": [{"$gt": ["$total_emails_sent", 0]}, {"$multiply": [{"$divide": ["$emails_clicked", "$total_emails_sent"]}, 100]}, 0]}
                    }
                }
            ]
            
            org_results = list(self.collection.aggregate(org_pipeline))
            org_stats = org_results[0] if org_results else {}
            
            # Format department analytics for API response
            department_analytics = []
            for dept in department_results:
                department_analytics.append({
                    "department": dept["department"] or "Unknown",
                    "employee_count": dept["employee_count"],
                    "total_sent": dept["total_sent"],
                    "opened": dept["opened"],
                    "clicked": dept["clicked"],
                    "open_rate": round(dept["open_rate"], 4),
                    "click_rate": round(dept["click_rate"], 4)
                })
            
            return {
                "organization": {
                    "organization_id": organization_id,
                    "total_employees": org_stats.get("total_employees", 0),
                    "analytics_period": "All time"
                },
                "email_campaign_stats": {
                    "total_emails_sent": org_stats.get("total_emails_sent", 0),
                    "emails_opened": org_stats.get("emails_opened", 0),
                    "emails_clicked": org_stats.get("emails_clicked", 0),
                    "open_rate": round(org_stats.get("open_rate", 0), 2),
                    "click_rate": round(org_stats.get("click_rate", 0), 2)
                },
                "department_analytics": department_analytics,
                "generated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            print(f"Error getting organization analytics: {e}")
            return {
                "organization": {"organization_id": organization_id, "total_employees": 0},
                "email_campaign_stats": {"total_emails_sent": 0, "emails_opened": 0, "emails_clicked": 0, "open_rate": 0, "click_rate": 0},
                "department_analytics": [],
                "error": str(e)
            }

    def get_high_risk_interactions(self, organization_id: str, limit: int = 10) -> List[Dict]:
        """Get high-risk interactions for organization"""
        try:
            pipeline = [
                {"$match": {
                    "employee.organization_id": organization_id,
                    "risk_data.should_trigger_risk_update": True
                }},
                {"$sort": {"analytics.time_to_first_click_seconds": 1}},
                {"$limit": limit},
                {"$project": {
                    "employee_name": "$employee.name",
                    "employee_id": "$employee.id",
                    "department": "$employee.department",
                    "simulation_id": 1,
                    "template_type": "$email_metadata.template_type",
                    "sent_at": "$email_metadata.sent_at",
                    "opened": "$analytics.is_opened",
                    "clicked": "$analytics.is_clicked",
                    "time_to_click_seconds": "$analytics.time_to_first_click_seconds",
                    "behavior_score": "$risk_data.behavior_score"
                }}
            ]
            
            return list(self.collection.aggregate(pipeline))
            
        except Exception as e:
            print(f"Error getting high-risk interactions: {e}")
            return []

    def get_high_risk_employees(self, organization_id, limit=10):
        """
        Get high-risk employees based on their simulation performance
        Returns employees with highest click rates and fastest interaction times
        """
        try:
            if not self.collection:
                print("MongoDB collection not available")
                return []

            pipeline = [
                # Match employees in organization with simulation data
                {"$match": {
                    "organization_id": organization_id,
                    "is_opened": {"$exists": True}
                }},
                
                # Group by employee to calculate risk metrics
                {"$group": {
                    "_id": {
                        "employee_id": "$employee_id", 
                        "employee_name": "$employee_name",
                        "employee_department": "$employee_department"
                    },
                    "total_emails": {"$sum": 1},
                    "emails_opened": {"$sum": {"$cond": ["$is_opened", 1, 0]}},
                    "emails_clicked": {"$sum": {"$cond": ["$is_clicked", 1, 0]}},
                    "avg_click_time": {"$avg": {"$cond": [
                        {"$and": ["$is_clicked", {"$ne": ["$clicked_at", None]}]},
                        {"$subtract": ["$clicked_at", "$sent_at"]},
                        None
                    ]}},
                    "fastest_click": {"$min": {"$cond": [
                        {"$and": ["$is_clicked", {"$ne": ["$clicked_at", None]}]},
                        {"$subtract": ["$clicked_at", "$sent_at"]},
                        None
                    ]}}
                }},
                
                # Calculate risk scores
                {"$addFields": {
                    "open_rate": {"$divide": ["$emails_opened", "$total_emails"]},
                    "click_rate": {"$divide": ["$emails_clicked", "$total_emails"]},
                    "risk_score": {"$add": [
                        {"$multiply": [{"$divide": ["$emails_clicked", "$total_emails"]}, 0.7]},  # 70% weight on clicks
                        {"$multiply": [{"$divide": ["$emails_opened", "$total_emails"]}, 0.3]}   # 30% weight on opens
                    ]},
                    "employee_id": "$_id.employee_id",
                    "employee_name": "$_id.employee_name", 
                    "department": "$_id.employee_department"
                }},
                
                # Filter for high-risk employees (> 0.3 risk score or fast clickers)
                {"$match": {
                    "$or": [
                        {"risk_score": {"$gt": 0.3}},
                        {"fastest_click": {"$lt": 300000}}  # Less than 5 minutes
                    ]
                }},
                
                # Sort by risk score descending
                {"$sort": {"risk_score": -1}},
                {"$limit": limit},
                
                # Final projection
                {"$project": {
                    "_id": 0,
                    "employee_id": 1,
                    "employee_name": 1,
                    "department": 1,
                    "total_emails": 1,
                    "emails_opened": 1,
                    "emails_clicked": 1,
                    "open_rate": {"$round": ["$open_rate", 3]},
                    "click_rate": {"$round": ["$click_rate", 3]},
                    "risk_score": {"$round": ["$risk_score", 3]},
                    "avg_click_time_minutes": {"$cond": [
                        {"$ne": ["$avg_click_time", None]},
                        {"$round": [{"$divide": ["$avg_click_time", 60000]}, 1]},
                        None
                    ]},
                    "fastest_click_minutes": {"$cond": [
                        {"$ne": ["$fastest_click", None]},
                        {"$round": [{"$divide": ["$fastest_click", 60000]}, 1]},
                        None
                    ]}
                }}
            ]
            
            results = list(self.collection.aggregate(pipeline))
            print(f"Found {len(results)} high-risk employees for organization {organization_id}")
            return results
            
        except Exception as e:
            print(f"Error getting high-risk employees: {e}")
            return []

# Singleton instance
email_tracking_mongo = EmailTrackingMongo()