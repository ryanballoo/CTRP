"""
Data Collection for ML Training
===============================

Collect and prepare data from MongoDB for ML model training
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import importlib.util
import sys
import os

# Import database connections
def import_database_models():
    """Import all necessary database models"""
    base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "database", "models"))
    
    models = {}
    
    # Import users model
    users_path = os.path.join(base_path, "users", "users.py")
    spec = importlib.util.spec_from_file_location("users", users_path)
    users_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(users_module)
    models['users'] = users_module
    
    # Import activity logs
    logs_path = os.path.join(base_path, "activity_logs", "activity_logs.py")
    spec = importlib.util.spec_from_file_location("activity_logs", logs_path)
    logs_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(logs_module)
    models['activity_logs'] = logs_module
    
    # Import user responses
    responses_path = os.path.join(base_path, "user_responses", "user_responses.py")
    spec = importlib.util.spec_from_file_location("user_responses", responses_path)
    responses_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(responses_module)
    models['user_responses'] = responses_module
    
    # Import simulation assignments
    assignments_path = os.path.join(base_path, "simulation_assignments", "simulation_assignments.py")
    spec = importlib.util.spec_from_file_location("simulation_assignments", assignments_path)
    assignments_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(assignments_module)
    models['simulation_assignments'] = assignments_module
    
    # Import progress model
    progress_path = os.path.join(base_path, "progress", "progress.py")
    spec = importlib.util.spec_from_file_location("progress", progress_path)
    progress_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(progress_module)
    models['progress'] = progress_module
    
    return models

class MLDataCollector:
    """Collect and prepare data for ML training"""
    
    def __init__(self):
        self.db_models = import_database_models()
    
    def collect_user_data(self, user_id: str) -> Dict:
        """Collect user data for ML prediction (alias for collect_user_features)"""
        features = self.collect_user_features(user_id)
        return features if features else {}
    
    def collect_user_features(self, user_id: str, days_back: int = 30) -> Optional[Dict]:
        """Collect comprehensive features for a specific user"""
        try:
            # Get user basic info
            user_data = self._get_user_data(user_id)
            if not user_data:
                return None
            
            # Get time range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days_back)
            
            # Collect various data sources
            activity_data = self._get_activity_data(user_id, start_date, end_date)
            simulation_data = self._get_simulation_data(user_id)
            behavioral_data = self._get_behavioral_data(user_id, start_date, end_date)
            
            # Combine all features
            features = {
                'user_id': user_id,
                **user_data,
                **activity_data,
                **simulation_data,
                **behavioral_data,
                'data_collection_date': end_date,
                'days_analyzed': days_back
            }
            
            return features
            
        except Exception as e:
            print(f"Error collecting features for user {user_id}: {e}")
            return None
    
    def _get_user_data(self, user_id: str) -> Dict:
        """Get basic user information"""
        try:
            if hasattr(self.db_models['users'], 'get_user_by_userID'):
                user = self.db_models['users'].get_user_by_userID(user_id)
                if user:
                    return {
                        'department': user.get('department', 'Unknown'),
                        'role': user.get('role', 'EMPLOYEE'),
                        'individual_risk': user.get('individualRisk', 0.0),
                        'status': user.get('status', 'ACTIVE'),
                        'account_age_days': self._calculate_account_age(user.get('createdAt'))
                    }
        except Exception as e:
            print(f"Error getting user data: {e}")
        
        return {
            'department': 'Unknown',
            'role': 'EMPLOYEE', 
            'individual_risk': 0.0,
            'status': 'ACTIVE',
            'account_age_days': 0
        }
    
    def _get_activity_data(self, user_id: str, start_date: datetime, end_date: datetime) -> Dict:
        """Get user activity patterns from MongoDB"""
        try:
            # Get activity logs for user in date range
            if hasattr(self.db_models['activity_logs'], 'get_logs_by_user'):
                user_logs = self.db_models['activity_logs'].get_logs_by_user(user_id)
                if user_logs:
                    # Calculate session metrics from logs
                    total_sessions = len(user_logs) if isinstance(user_logs, list) else 1
                    days_active = (end_date - start_date).days or 1
                    avg_sessions_per_week = (total_sessions / days_active) * 7
                    
                    return {
                        'total_sessions': total_sessions,
                        'avg_sessions_per_week': avg_sessions_per_week,
                        'avg_session_duration': 45.0,  # Default session duration
                        'login_consistency': min(2.0, avg_sessions_per_week / 7),
                        'missed_trainings': 0,  # Will be calculated from progress data
                        'feedback_participation_rate': 0.5  # Default participation rate
                    }
            
            # Fallback to minimal real data
            return {
                'total_sessions': 1,
                'avg_sessions_per_week': 1.0,
                'avg_session_duration': 30.0,
                'login_consistency': 0.5,
                'missed_trainings': 0,
                'feedback_participation_rate': 0.5
            }
        except Exception as e:
            print(f"Error getting activity data: {e}")
            return {
                'total_sessions': 0,
                'avg_sessions_per_week': 0,
                'avg_session_duration': 0,
                'login_consistency': 0,
                'missed_trainings': 0,
                'feedback_participation_rate': 0
            }
    
    def _get_simulation_data(self, user_id: str) -> Dict:
        """Get simulation performance data from MongoDB"""
        try:
            # Get user responses from database
            if hasattr(self.db_models['user_responses'], 'get_all_responses_byUser'):
                user_responses = self.db_models['user_responses'].get_all_responses_byUser(user_id)
                
                if user_responses:
                    total_simulations = len(user_responses)
                    
                    # Count failed responses (CLICKED, ENTERED_CREDENTIALS)
                    failed_responses = [r for r in user_responses if r.get('response') in ['CLICKED', 'ENTERED_CREDENTIALS']]
                    failed_simulations = len(failed_responses)
                    
                    # Calculate click-through rate
                    clicked_responses = [r for r in user_responses if r.get('response') == 'CLICKED']
                    click_through_rate = len(clicked_responses) / total_simulations
                    
                    # Calculate report rate (IGNORED = reported/recognized)
                    ignored_responses = [r for r in user_responses if r.get('response') == 'IGNORED']
                    report_phishing_rate = len(ignored_responses) / total_simulations
                    
                    # Get last simulation date
                    last_simulation_date = max([r.get('time', datetime.utcnow()) for r in user_responses])
                    
                    return {
                        'total_simulations': total_simulations,
                        'failed_simulations': failed_simulations,
                        'success_rate': (total_simulations - failed_simulations) / total_simulations,
                        'avg_response_time': 120.0,  # Default response time in seconds
                        'click_through_rate': click_through_rate,
                        'report_phishing_rate': report_phishing_rate,
                        'last_simulation_date': last_simulation_date
                    }
            
            # No simulation data found - return defaults
            return {
                'total_simulations': 0,
                'failed_simulations': 0,
                'success_rate': 0.5,
                'avg_response_time': 0,
                'click_through_rate': 0,
                'report_phishing_rate': 0,
                'last_simulation_date': datetime.utcnow()
            }
        except Exception as e:
            print(f"Error getting simulation data: {e}")
            return {
                'total_simulations': 0,
                'failed_simulations': 0,
                'success_rate': 0.5,
                'avg_response_time': 0,
                'click_through_rate': 0,
                'report_phishing_rate': 0,
                'last_simulation_date': datetime.utcnow()
            }
    
    def _get_behavioral_data(self, user_id: str, start_date: datetime, end_date: datetime) -> Dict:
        """Get behavioral patterns from MongoDB"""
        try:
            # Get progress data from database
            progress_data = None
            if 'progress' in self.db_models and hasattr(self.db_models['progress'], 'get_progress_by_user'):
                progress_data = self.db_models['progress'].get_progress_by_user(user_id)
            
            if progress_data:
                completed_modules = progress_data.get('completeModules', [])
                incomplete_modules = progress_data.get('incompleteModules', [])
                total_modules = len(completed_modules) + len(incomplete_modules)
                
                training_completion_rate = len(completed_modules) / max(total_modules, 1)
                
                # Estimate days since training based on completion rate
                days_since_training = 30 if training_completion_rate > 0.8 else 90
                
                return {
                    'days_since_training': days_since_training,
                    'training_completion_rate': training_completion_rate,
                    'security_awareness_score': training_completion_rate,  # Use completion as awareness proxy
                    'no_of_failed_quizzes': len(incomplete_modules),
                    'no_of_quizzes_passed': len(completed_modules)
                }
            
            # No progress data - return defaults
            return {
                'days_since_training': 180,  # Default 6 months
                'training_completion_rate': 0.0,
                'security_awareness_score': 0.3,  # Low default
                'no_of_failed_quizzes': 0,
                'no_of_quizzes_passed': 0
            }
        except Exception as e:
            print(f"Error getting behavioral data: {e}")
            return {
                'days_since_training': 180,
                'training_completion_rate': 0.0,
                'security_awareness_score': 0.3,
                'no_of_failed_quizzes': 0,
                'no_of_quizzes_passed': 0
            }
    
    def _calculate_account_age(self, created_at) -> int:
        """Calculate account age in days"""
        if created_at:
            return (datetime.utcnow() - created_at).days
        return 0
    
    def prepare_training_data(self, organization_id: str = None) -> List[Dict]:
        """Prepare training data for ML models"""
        try:
            df, _ = self.collect_training_dataset()
            return df.to_dict('records') if not df.empty else []
        except Exception as e:
            print(f"Error preparing training data: {e}")
            return []
    
    def collect_training_dataset(self, user_ids: List[str] = None, 
                               days_back: int = 30, 
                               min_samples: int = 50) -> Tuple[pd.DataFrame, List[str]]:
        """Collect complete training dataset"""
        
        if user_ids is None:
            # Get all users from database
            try:
                if hasattr(self.db_models['users'], 'get_all_users'):
                    all_users = self.db_models['users'].get_all_users()
                    user_ids = [user.get('userID') for user in all_users if user.get('userID')]
                else:
                    # Generate mock user IDs for testing
                    user_ids = [f"USR-{i:06d}" for i in range(1, min_samples + 1)]
            except Exception as e:
                print(f"Error getting user list: {e}")
                user_ids = [f"USR-{i:06d}" for i in range(1, min_samples + 1)]
        
        # Collect features for all users
        training_data = []
        failed_users = []
        
        for user_id in user_ids:
            features = self.collect_user_features(user_id, days_back)
            if features:
                # Add labels for supervised learning
                features.update(self._generate_labels(features))
                training_data.append(features)
            else:
                failed_users.append(user_id)
        
        # Convert to DataFrame
        df = pd.DataFrame(training_data)
        
        print(f"✅ Collected {len(training_data)} user records")
        if failed_users:
            print(f"⚠️ Failed to collect data for {len(failed_users)} users")
        
        return df, failed_users
    
    def _generate_labels(self, features: Dict) -> Dict:
        """Generate training labels based on features"""
        
        # Risk scoring label (binary classification)
        risk_factors = [
            features.get('failed_simulations', 0) / max(features.get('total_simulations', 1), 1),
            features.get('missed_trainings', 0) / 10,  # Normalize
            features.get('no_of_failed_quizzes', 0) / 10,  # Normalize
            1 - features.get('report_phishing_rate', 0.5)  # Lower reporting = higher risk
        ]
        
        avg_risk = np.mean(risk_factors)
        is_high_risk = avg_risk > 0.6
        
        # Anomaly label (for anomaly detection)
        anomaly_score = (
            features.get('missed_trainings', 0) / 10 +  # Normalize
            features.get('no_of_failed_quizzes', 0) / 10 +  # Normalize
            (1 - features.get('feedback_participation_rate', 0.5))  # Low participation = higher anomaly
        ) / 3
        
        is_anomaly = anomaly_score > 0.7
        
        return {
            'is_high_risk': is_high_risk,
            'risk_score': avg_risk,
            'is_anomaly': is_anomaly,
            'anomaly_score': anomaly_score,
            'needs_training': features.get('days_since_training', 0) > 90
        }
    
    def prepare_feature_matrix(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """Prepare clean feature matrix for ML training"""
        
        # Define feature columns (exclude metadata and labels)
        feature_columns = [
            'individual_risk', 'account_age_days', 'total_sessions', 'avg_sessions_per_week',
            'avg_session_duration', 'login_consistency', 'missed_trainings',
            'feedback_participation_rate', 'total_simulations', 'failed_simulations',
            'success_rate', 'avg_response_time', 'click_through_rate', 'report_phishing_rate',
            'days_since_training', 'training_completion_rate', 'security_awareness_score',
            'no_of_failed_quizzes', 'no_of_quizzes_passed'
        ]
        
        # Select only feature columns that exist in the dataframe
        available_features = [col for col in feature_columns if col in df.columns]
        
        # Create feature matrix
        X = df[available_features].copy()
        
        # Handle missing values
        X = X.fillna(X.median())
        
        # Handle categorical variables if any
        categorical_columns = ['department', 'role', 'status']
        for col in categorical_columns:
            if col in df.columns:
                # One-hot encode categorical variables
                dummies = pd.get_dummies(df[col], prefix=col)
                X = pd.concat([X, dummies], axis=1)
                available_features.extend(dummies.columns.tolist())
        
        return X, available_features

class UserBehaviorCollector(MLDataCollector):
    """Alias for MLDataCollector for backward compatibility"""
    
    def extract_features(self, user_id: str, days_back: int = 7) -> Optional[Dict]:
        """Extract features for a user (alias for collect_user_features)"""
        return self.collect_user_features(user_id, days_back)
    
    def collect_batch_features(self, user_ids: List[str]) -> List[Dict]:
        """Collect features for multiple users"""
        features = []
        for user_id in user_ids:
            user_features = self.collect_user_features(user_id)
            if user_features:
                features.append(user_features)
        return features

class DataCollector(MLDataCollector):
    """Another alias for MLDataCollector"""
    pass

# Global data collector instances
ml_data_collector = MLDataCollector()
user_behavior_collector = UserBehaviorCollector()
data_collector = DataCollector()