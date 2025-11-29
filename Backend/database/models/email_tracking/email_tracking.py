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
        
        # Extract employee data for both nested and flat storage
        employee_id = user_data.get("userID") if user_data else simulation_data.get("employee_id", "")
        employee_first = user_data.get("firstName", "") if user_data else ""
        employee_last = user_data.get("lastName", "") if user_data else ""
        employee_name = f"{employee_first} {employee_last}".strip() if employee_first or employee_last else simulation_data.get("employee_name", "")
        employee_dept = user_data.get("department") if user_data else simulation_data.get("employee_department", "")
        organization_id = user_data.get("organizationID") if user_data else simulation_data.get("organization_id", "")
        
        tracking_record = {
            "tracking_id": tracking_id,
            "simulation_id": simulation_data.get("simulation_id"),
            "user_id": simulation_data.get("user_id"),
            "email_address": simulation_data.get("email_address"),
            
            # Flat fields for backward compatibility with existing queries
            "employee_id": employee_id,
            "employee_name": employee_name,
            "employee_department": employee_dept,
            "organization_id": organization_id,
            
            # Nested employee information (for future use)
            "employee": {
                "id": employee_id,
                "name": employee_name,
                "department": employee_dept,
                "job_title": user_data.get("jobTitle", "") if user_data else simulation_data.get("employee_job_title", ""),
                "organization_id": organization_id,
                "manager_email": simulation_data.get("employee_manager_email", "")
            },
            
            # Flat email fields for backward compatibility
            "subject": simulation_data.get("subject", ""),
            "template_type": simulation_data.get("template_type", "corporate_urgent"),
            "sender_profile": simulation_data.get("sender_profile", "corporate_generic"),
            "sent_at": datetime.utcnow(),
            
            # Nested email metadata (for future use)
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
            
            # Flat analytics fields for backward compatibility with existing queries
            "is_opened": False,
            "is_clicked": False,
            "opened_at": None,
            "clicked_at": None,
            "open_count": 0,
            "click_count": 0,
            
            # Nested analytics data (for future use)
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
            
            # Risk assessment data (flat fields for compatibility)
            "initial_risk_score": user_data.get("risk_score", 30) if user_data else 30,  # 0-100 scale, default 30
            "risk_score_updated": False,
            "risk_impact_calculated": False,
            "should_trigger_risk_update": False,
            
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
            
            # Update analytics based on event type (both flat and nested fields)
            analytics_update = {"updated_at": current_time}
            
            if event_type == "opened":
                # Update flat fields
                analytics_update.update({
                    "is_opened": True,
                    "opened_at": current_time if not tracking_record.get("opened_at") else tracking_record.get("opened_at"),
                    "open_count": tracking_record.get("open_count", 0) + 1
                })
                
                # Update nested fields
                analytics_update.update({
                    "analytics.is_opened": True,
                    "analytics.open_count": tracking_record["analytics"]["open_count"] + 1,
                    "analytics.last_opened_at": current_time
                })
                
                # Set first opened time if not set
                if not tracking_record["analytics"]["first_opened_at"]:
                    analytics_update["analytics.first_opened_at"] = current_time
                    
                    # Calculate time to first open
                    sent_time = tracking_record.get("sent_at") or tracking_record["email_metadata"]["sent_at"]
                    time_diff = (current_time - sent_time).total_seconds()
                    analytics_update["analytics.time_to_first_open_seconds"] = time_diff
            
            elif event_type == "clicked":
                # Update flat fields
                analytics_update.update({
                    "is_clicked": True,
                    "clicked_at": current_time if not tracking_record.get("clicked_at") else tracking_record.get("clicked_at"),
                    "click_count": tracking_record.get("click_count", 0) + 1
                })
                
                # Update nested fields
                analytics_update.update({
                    "analytics.is_clicked": True,
                    "analytics.click_count": tracking_record["analytics"]["click_count"] + 1,
                    "analytics.last_clicked_at": current_time
                })
                
                # Set first clicked time if not set
                if not tracking_record["analytics"]["first_clicked_at"]:
                    analytics_update["analytics.first_clicked_at"] = current_time
                    
                    # Calculate time to first click
                    sent_time = tracking_record.get("sent_at") or tracking_record["email_metadata"]["sent_at"]
                    time_diff = (current_time - sent_time).total_seconds()
                    analytics_update["analytics.time_to_first_click_seconds"] = time_diff
                    
                    # Mark for risk update if clicked quickly (< 5 minutes)
                    if time_diff < 300:  # 5 minutes
                        analytics_update["should_trigger_risk_update"] = True
            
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
            # Get departments from users collection instead of email tracking
            from database.models.users import users as user_repo
            users_in_org = user_repo.getUsersByOrganization(organization_id)
            
            # Group users by department
            dept_stats = {}
            for user in users_in_org:
                dept = user.get('department', 'Unknown')
                if dept not in dept_stats:
                    dept_stats[dept] = {'employees': 0, 'total_sent': 0, 'opened': 0, 'clicked': 0}
                dept_stats[dept]['employees'] += 1
            
            # Get email stats from tracking collection
            pipeline = [
                {"$match": {"organization_id": organization_id}},
                {
                    "$group": {
                        "_id": "$employee_department",
                        "total_sent": {"$sum": 1},
                        "opened": {"$sum": {"$cond": [{"$eq": ["$is_opened", True]}, 1, 0]}},
                        "clicked": {"$sum": {"$cond": [{"$eq": ["$is_clicked", True]}, 1, 0]}}
                    }
                }
            ]
            
            email_results = list(self.collection.aggregate(pipeline))
            
            # Merge email stats with department stats
            for email_dept in email_results:
                dept_name = email_dept['_id'] or 'Unknown'
                if dept_name in dept_stats:
                    dept_stats[dept_name].update({
                        'total_sent': email_dept['total_sent'],
                        'opened': email_dept['opened'],
                        'clicked': email_dept['clicked']
                    })
            
            # Get overall organization stats including unique simulations
            org_pipeline = [
                {"$match": {"organization_id": organization_id}},
                {
                    "$group": {
                        "_id": None,
                        "total_emails_sent": {"$sum": 1},
                        "emails_opened": {"$sum": {"$cond": [{"$eq": ["$is_opened", True]}, 1, 0]}},
                        "emails_clicked": {"$sum": {"$cond": [{"$eq": ["$is_clicked", True]}, 1, 0]}},
                        "unique_simulations": {"$addToSet": "$simulation_id"}  # Count unique campaigns
                    }
                }
            ]
            
            org_results = list(self.collection.aggregate(org_pipeline))
            org_stats = org_results[0] if org_results else {}
            
            # Calculate organization-wide rates
            total_sent = org_stats.get("total_emails_sent", 0)
            total_opened = org_stats.get("emails_opened", 0)
            total_clicked = org_stats.get("emails_clicked", 0)
            unique_campaigns = len(org_stats.get("unique_simulations", [])) if org_stats.get("unique_simulations") else 0
            
            org_open_rate = (total_opened / total_sent * 100) if total_sent > 0 else 0
            org_click_rate = (total_clicked / total_sent * 100) if total_sent > 0 else 0
            
            # Format department analytics using actual departments
            department_analytics = []
            for dept_name, stats in dept_stats.items():
                open_rate = stats['opened'] / stats['total_sent'] if stats['total_sent'] > 0 else 0
                click_rate = stats['clicked'] / stats['total_sent'] if stats['total_sent'] > 0 else 0
                
                department_analytics.append({
                    "department": dept_name,
                    "employee_count": stats['employees'],
                    "total_sent": stats['total_sent'],
                    "opened": stats['opened'],
                    "clicked": stats['clicked'],
                    "open_rate": round(open_rate, 4),
                    "click_rate": round(click_rate, 4)
                })
            
            return {
                "organization": {
                    "organization_id": organization_id,
                    "total_employees": len(users_in_org),
                    "analytics_period": "All time"
                },
                "email_campaign_stats": {
                    "total_campaigns": unique_campaigns,  # Number of unique simulations/campaigns
                    "total_emails_sent": total_sent,      # Total individual emails sent
                    "emails_opened": total_opened,
                    "emails_clicked": total_clicked,
                    "open_rate": round(org_open_rate, 2),
                    "click_rate": round(org_click_rate, 2)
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
            if self.collection is None:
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
                    "emails_opened": {"$sum": {"$cond": [{"$eq": ["$is_opened", True]}, 1, 0]}},
                    "emails_clicked": {"$sum": {"$cond": [{"$eq": ["$is_clicked", True]}, 1, 0]}},
                    "avg_click_time": {"$avg": {"$cond": [
                        {"$and": [{"$eq": ["$is_clicked", True]}, {"$ne": ["$clicked_at", None]}]},
                        {"$subtract": ["$clicked_at", "$sent_at"]},
                        None
                    ]}},
                    "fastest_click": {"$min": {"$cond": [
                        {"$and": [{"$eq": ["$is_clicked", True]}, {"$ne": ["$clicked_at", None]}]},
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

    def get_simulation_participants(self, simulation_id: str) -> List[Dict]:
        """
        Get all employees who interacted with a specific simulation
        Returns employee details, department, and interaction analytics
        """
        try:
            # DEBUG: Check if simulation exists
            sim_count = self.collection.count_documents({"simulation_id": simulation_id})
            print(f"DEBUG: Found {sim_count} documents with simulation_id {simulation_id}")
            
            if sim_count > 0:
                sample = self.collection.find_one({"simulation_id": simulation_id})
                print(f"  Sample doc keys: {list(sample.keys())}")
            
            pipeline = [
                # Match records for this simulation
                {"$match": {"simulation_id": simulation_id}},
                
                # Group by employee to aggregate their interactions
                {"$group": {
                    "_id": "$employee_id",
                    "employee_name": {"$first": "$name"},
                    "department": {"$first": "$employee_department"},
                    "email_address": {"$first": "$email_address"},
                    "sent_at": {"$first": "$sent_at"},
                    "is_opened": {"$max": "$is_opened"},
                    "is_clicked": {"$max": "$is_clicked"},
                    "opened_at": {"$first": "$opened_at"},
                    "clicked_at": {"$first": "$clicked_at"},
                    "risk_score": {"$first": "$risk_score"},
                    "template_type": {"$first": "$template_type"}
                }},
                
                # Add computed fields
                {"$addFields": {
                    "employee_id": "$_id",
                    "open_count": {"$cond": [{"$eq": ["$is_opened", True]}, 1, 0]},
                    "click_count": {"$cond": [{"$eq": ["$is_clicked", True]}, 1, 0]},
                    "interaction_status": {"$cond": [
                        {"$eq": ["$is_clicked", True]}, "Clicked",
                        {"$cond": [{"$eq": ["$is_opened", True]}, "Opened", "Sent (No Interaction)"]}
                    ]}
                }},
                
                # Sort by interaction level (clicked > opened > no interaction)
                {"$sort": {"is_clicked": -1, "is_opened": -1, "employee_name": 1}},
                
                # Project final fields
                {"$project": {
                    "_id": 0,
                    "employee_id": 1,
                    "employee_name": 1,
                    "department": 1,
                    "email_address": 1,
                    "sent_at": 1,
                    "is_opened": 1,
                    "is_clicked": 1,
                    "open_count": 1,
                    "click_count": 1,
                    "opened_at": 1,
                    "clicked_at": 1,
                    "risk_score": {"$round": [{"$ifNull": ["$risk_score", 30]}, 0]},  # 0-100 scale, default 30
                    "interaction_status": 1,
                    "template_type": 1
                }}
            ]
            
            results = list(self.collection.aggregate(pipeline))
            print(f"Found {len(results)} participants for simulation {simulation_id}")
            
            # Post-process: Enrich with user data from users database if missing
            from database.models.users.users import get_user_by_email
            for result in results:
                employee_name = result.get('employee_name', '')
                email_address = result.get('email_address', '')
                department = result.get('department', '')
                
                # Always try to fetch from users DB to get the most accurate data
                try:
                    user = get_user_by_email(email_address) if email_address else None
                    if user:
                        first_name = user.get('firstName', '')
                        last_name = user.get('lastName', '')
                        user_dept = user.get('department', '')
                        user_risk = user.get('risk_score', None)  # Use lowercase underscore (0-100 scale)
                        
                        # Update name if missing or user DB has better data
                        if (not employee_name or employee_name == 'Unknown') and (first_name or last_name):
                            result['employee_name'] = f"{first_name} {last_name}".strip()
                        
                        # Update department if missing or user DB has better data
                        if (not department or department == 'Unknown Dept') and user_dept:
                            result['department'] = user_dept
                        
                        # Always use risk score from users DB if available (most accurate, 0-100 scale)
                        if user_risk is not None:
                            result['risk_score'] = int(user_risk)  # Integer, 0-100 scale
                        
                        print(f"  Enriched participant data for {email_address}: {result.get('employee_name')} - {result.get('department')} - Risk: {result.get('risk_score')}")
                except Exception as e:
                    print(f"Warning: Could not enrich participant data for {email_address}: {e}")
            
            return results
            
        except Exception as e:
            print(f"Error getting simulation participants: {e}")
            import traceback
            traceback.print_exc()
            return []

    def get_employee_interaction_history(self, organization_id: str, months: int = 6) -> List[Dict]:
        """
        Get employee interaction history over the past N months
        Returns aggregated data showing who interacted with which simulations
        """
        try:
            from datetime import datetime, timedelta
            
            # DEBUG: Check ALL documents for each employee to get accurate counts
            all_docs = list(self.collection.find(
                {"organization_id": organization_id},
                {"employee_id": 1, "employee_name": 1, "email_address": 1, "simulation_id": 1, "is_opened": 1, "is_clicked": 1, "sent_at": 1}
            ))
            
            print(f"\nDEBUG: Full analysis for org {organization_id}:")
            print(f"  Total docs in org: {len(all_docs)}")
            
            if all_docs:
                # Group by employee to show per-employee stats
                employee_data = {}
                for doc in all_docs:
                    emp_id = doc.get('employee_id')
                    emp_name = doc.get('employee_name', 'Unknown')
                    email = doc.get('email_address', 'No email')
                    
                    if emp_id not in employee_data:
                        employee_data[emp_id] = {
                            'name': emp_name,
                            'email': email,
                            'simulations': set(),
                            'opened_sims': set(),
                            'clicked_sims': set(),
                            'total_docs': 0
                        }
                    
                    employee_data[emp_id]['total_docs'] += 1
                    sim_id = doc.get('simulation_id')
                    if sim_id:
                        employee_data[emp_id]['simulations'].add(sim_id)
                        if doc.get('is_opened') is True:
                            employee_data[emp_id]['opened_sims'].add(sim_id)
                        if doc.get('is_clicked') is True:
                            employee_data[emp_id]['clicked_sims'].add(sim_id)
                
                # Show data for employees with interactions
                print(f"\n  Employees with interactions:")
                for emp_id, data in sorted(employee_data.items(), key=lambda x: len(x[1]['clicked_sims']), reverse=True):
                    if len(data['clicked_sims']) > 0 or len(data['opened_sims']) > 0:
                        print(f"    {data['name']} ({emp_id}) - Email: {data['email']}")
                        print(f"      Total docs: {data['total_docs']}")
                        print(f"      Unique simulations: {len(data['simulations'])}")
                        print(f"      Opened simulations: {len(data['opened_sims'])}")
                        print(f"      Clicked simulations: {len(data['clicked_sims'])}")
                        if len(data['clicked_sims']) > 0:
                            print(f"      Clicked sim IDs: {list(data['clicked_sims'])}")
            
            # Calculate date range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=30 * months)
            
            pipeline = [
                # Match records in date range for this organization
                {"$match": {
                    "organization_id": organization_id,
                    "sent_at": {"$gte": start_date, "$lte": end_date}
                }},
                
                # Group by EMAIL ADDRESS to avoid duplicate names (email is unique per person)
                {"$group": {
                    "_id": "$email_address",
                    "employee_id": {"$first": "$employee_id"},
                    "employee_name": {"$first": "$employee_name"},
                    "department": {"$first": "$employee_department"},
                    "all_simulations": {"$addToSet": "$simulation_id"},  # All unique simulation IDs
                    "opened_simulations": {"$addToSet": {"$cond": [
                        {"$eq": ["$is_opened", True]}, 
                        "$simulation_id", 
                        "$$REMOVE"
                    ]}},  # Unique simulation IDs where opened
                    "clicked_simulations": {"$addToSet": {"$cond": [
                        {"$eq": ["$is_clicked", True]}, 
                        "$simulation_id", 
                        "$$REMOVE"
                    ]}},  # Unique simulation IDs where clicked
                    "last_interaction_date": {"$max": {"$cond": [
                        {"$eq": ["$is_clicked", True]},
                        "$clicked_at",
                        {"$cond": [
                            {"$eq": ["$is_opened", True]},
                            "$opened_at",
                            "$sent_at"
                        ]}
                    ]}}
                }},
                
                # Add computed fields for counts
                {"$addFields": {
                    "total_simulations": {"$size": "$all_simulations"},
                    "opened_count": {"$size": "$opened_simulations"},
                    "clicked_count": {"$size": "$clicked_simulations"},
                    "email_address": "$_id"  # _id is email_address from grouping
                }},
                
                # Filter: only include employees who actually interacted (opened or clicked)
                {"$match": {
                    "$or": [
                        {"opened_count": {"$gt": 0}},
                        {"clicked_count": {"$gt": 0}}
                    ]
                }},
                
                # Sort by most active (clicked > opened > total simulations)
                {"$sort": {"clicked_count": -1, "opened_count": -1, "total_simulations": -1}},
                
                # Project final fields
                {"$project": {
                    "_id": 0,
                    "employee_id": 1,
                    "email_address": 1,
                    "employee_name": 1,
                    "department": 1,
                    "total_simulations": 1,
                    "opened_count": 1,
                    "clicked_count": 1,
                    "last_interaction_date": 1
                }}
            ]
            
            results = list(self.collection.aggregate(pipeline))
            print(f"Found interaction history for {len(results)} employees in organization {organization_id}")
            
            # Post-process: Fetch names from users database by email if name is missing
            from database.models.users.users import get_user_by_email
            for result in results:
                employee_name = result.get('employee_name', '')
                email_address = result.get('email_address', '')
                
                # If employee_name is missing/Unknown, try to fetch from users DB by email
                if not employee_name or employee_name == 'Unknown':
                    try:
                        # Try to get user by email address
                        user = get_user_by_email(email_address) if email_address else None
                        if user:
                            first_name = user.get('firstName', '')
                            last_name = user.get('lastName', '')
                            department = user.get('department', '')
                            
                            if first_name or last_name:
                                result['employee_name'] = f"{first_name} {last_name}".strip()
                            if department and not result.get('department'):
                                result['department'] = department
                            
                            print(f"  Enriched user data for {email_address}: {result['employee_name']}")
                    except Exception as e:
                        print(f"Warning: Could not fetch user data for {email_address}: {e}")
            
            return results
            
        except Exception as e:
            print(f"Error getting employee interaction history: {e}")
            import traceback
            traceback.print_exc()
            return []

    def get_latest_simulation_id(self, organization_id: str) -> Optional[str]:
        """
        Get the most recent simulation ID for an organization
        """
        try:
            result = self.collection.find_one(
                {"organization_id": organization_id},
                sort=[("sent_at", -1)]
            )
            if result:
                return result.get("simulation_id")
            return None
        except Exception as e:
            print(f"Error getting latest simulation ID: {e}")
            return None

    def get_recent_simulations(self, organization_id: str, limit: int = 5) -> List[Dict]:
        """
        Get the most recent simulations for an organization with summary stats
        
        Args:
            organization_id: Organization ID to filter by
            limit: Number of recent simulations to return (default 5)
            
        Returns:
            List of simulation summaries with id, subject, sent_at, and participant counts
        """
        try:
            pipeline = [
                {"$match": {"organization_id": organization_id}},
                {"$group": {
                    "_id": "$simulation_id",
                    "subject": {"$first": "$subject"},
                    "sent_at": {"$max": "$sent_at"},
                    "total_recipients": {"$sum": 1},
                    "opened_count": {"$sum": {"$cond": [{"$eq": ["$is_opened", True]}, 1, 0]}},
                    "clicked_count": {"$sum": {"$cond": [{"$eq": ["$is_clicked", True]}, 1, 0]}}
                }},
                {"$sort": {"sent_at": -1}},
                {"$limit": limit},
                {"$project": {
                    "_id": 0,
                    "simulation_id": "$_id",
                    "subject": 1,
                    "sent_at": 1,
                    "total_recipients": 1,
                    "opened_count": 1,
                    "clicked_count": 1
                }}
            ]
            
            results = list(self.collection.aggregate(pipeline))
            return results
            
        except Exception as e:
            print(f"Error getting recent simulations: {e}")
            import traceback
            traceback.print_exc()
            return []

# Singleton instance
email_tracking_mongo = EmailTrackingMongo()