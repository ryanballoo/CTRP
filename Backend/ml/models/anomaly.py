"""
Anomaly Detection Models
========================

Anomaly detection for identifying unusual user behavior using database features
"""

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import numpy as np
import pandas as pd
import joblib
import mlflow
from typing import Dict, Any, List
from datetime import datetime, timedelta
from database.models.users import users as user_repo
from database.models.risk_scores import risk_scores as risk_repo
from database.models.activity_logs import activity_logs as log_repo
from database.models.progress import progress as progress_repo

class AnomalyDetector:
    """Anomaly detection for user behavior using real database features"""
    
    def __init__(self):
        self.model = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = []
    
    def extract_features_from_db(self, user_id: str) -> np.ndarray:
        """Extract features from actual database collections"""
        
        # Get user data
        user = user_repo.get_user_by_userID(user_id)
        if not user:
            return np.zeros(8).reshape(1, -1)
        
        # Get risk scores for user
        risk_scores = risk_repo.get_risks_by_user(user_id)
        
        # Get activity logs for user (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        # Get progress data
        progress_data = progress_repo.get_progress_by_user(user_id)
        
        # Calculate features from database
        # Use appropriate risk field based on user role
        risk_value = user.get('individualRisk', 0.0) if user.get('role') == 'SECURITYADMIN' else user.get('risk_score', 0.0)
        features = {
            'individual_risk': risk_value,
            'days_since_last_login': self._days_since_last_login(user.get('lastLogin')),
            'account_age_days': self._account_age_days(user.get('accountCreation')),
            'total_risk_assessments': len(risk_scores),
            'avg_risk_score': np.mean([r.get('score', 0) for r in risk_scores]) if risk_scores else 0,
            'high_risk_count': len([r for r in risk_scores if r.get('riskLevel') == 'HIGH']),
            'completed_modules': len(progress_data.get('completeModules', [])) if progress_data else 0,
            'incomplete_modules': len(progress_data.get('incompleteModules', [])) if progress_data else 0
        }
        
        self.feature_names = list(features.keys())
        return np.array(list(features.values())).reshape(1, -1)
    
    def _days_since_last_login(self, last_login) -> float:
        """Calculate days since last login"""
        if not last_login:
            return 999.0  # Never logged in
        if isinstance(last_login, str):
            return 999.0
        return (datetime.utcnow() - last_login).days
    
    def _account_age_days(self, account_creation) -> float:
        """Calculate account age in days"""
        if not account_creation:
            return 0.0
        if isinstance(account_creation, str):
            return 0.0
        return (datetime.utcnow() - account_creation).days
    
    def train(self, user_ids: List[str]) -> Dict:
        """Train anomaly detection model on user data"""
        
        with mlflow.start_run(run_name="anomaly_detection_training"):
            # Extract features for all users
            feature_matrix = []
            valid_users = []
            
            for user_id in user_ids:
                try:
                    features = self.extract_features_from_db(user_id)
                    if features is not None and not np.isnan(features).any():
                        feature_matrix.append(features.flatten())
                        valid_users.append(user_id)
                except Exception as e:
                    print(f"Error extracting features for {user_id}: {e}")
                    continue
            
            if len(feature_matrix) < 5:
                raise ValueError("Not enough valid training data")
            
            X = np.array(feature_matrix)
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train model
            self.model.fit(X_scaled)
            
            # Get anomaly scores for validation
            anomaly_scores = self.model.decision_function(X_scaled)
            predictions = self.model.predict(X_scaled)
            
            # Calculate metrics
            n_anomalies = len([p for p in predictions if p == -1])
            anomaly_rate = n_anomalies / len(predictions)
            
            # Log metrics
            mlflow.log_metric("training_samples", len(X))
            mlflow.log_metric("anomaly_rate", anomaly_rate)
            mlflow.log_metric("n_anomalies", n_anomalies)
            mlflow.log_param("contamination", self.model.contamination)
            mlflow.log_param("feature_count", len(self.feature_names))
            
            # Log model
            mlflow.sklearn.log_model(self.model, "anomaly_model")
            
            self.is_trained = True
            
            return {
                'training_samples': len(X),
                'anomaly_rate': anomaly_rate,
                'n_anomalies': n_anomalies,
                'feature_names': self.feature_names,
                'anomaly_scores_range': {
                    'min': float(np.min(anomaly_scores)),
                    'max': float(np.max(anomaly_scores)),
                    'mean': float(np.mean(anomaly_scores))
                }
            }
    
    def detect_anomaly(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Detect if user behavior is anomalous using database features"""
        
        if not self.is_trained:
            # Return default for untrained model
            return {
                'is_anomaly': False, 
                'anomaly_score': 0.0,
                'confidence': 0.0,
                'reason': 'Model not trained'
            }
        
        user_id = user_data.get('userID')
        if not user_id:
            return {
                'is_anomaly': False,
                'anomaly_score': 0.0,
                'confidence': 0.0,
                'reason': 'No userID provided'
            }
        
        try:
            # Extract features from database
            features = self.extract_features_from_db(user_id)
            features_scaled = self.scaler.transform(features)
            
            # Get prediction and score
            prediction = self.model.predict(features_scaled)[0]
            anomaly_score = self.model.decision_function(features_scaled)[0]
            
            is_anomaly = prediction == -1
            
            # Calculate confidence (distance from decision boundary)
            confidence = abs(anomaly_score) / 0.5  # Normalize to 0-1 range
            confidence = min(confidence, 1.0)
            
            # Determine reason if anomalous
            reason = ""
            if is_anomaly:
                feature_values = dict(zip(self.feature_names, features.flatten()))
                reasons = []
                
                if feature_values.get('days_since_last_login', 0) > 30:
                    reasons.append("Long time since last login")
                if feature_values.get('avg_risk_score', 0) > 80:
                    reasons.append("High average risk score")
                if feature_values.get('high_risk_count', 0) > 3:
                    reasons.append("Multiple high-risk assessments")
                if feature_values.get('individual_risk', 0) > 70:
                    reasons.append("High individual risk score")
                
                reason = "; ".join(reasons) if reasons else "Unusual behavior pattern detected"
            
            return {
                'is_anomaly': bool(is_anomaly),
                'anomaly_score': float(anomaly_score),
                'confidence': float(confidence),
                'reason': reason,
                'feature_values': dict(zip(self.feature_names, features.flatten())) if is_anomaly else {}
            }
            
        except Exception as e:
            return {
                'is_anomaly': False,
                'anomaly_score': 0.0,
                'confidence': 0.0,
                'reason': f'Error in anomaly detection: {str(e)}'
            }
    
    def save_model(self, path: str = "ml/artifacts/anomaly/"):
        """Save trained anomaly detection model"""
        import os
        os.makedirs(path, exist_ok=True)
        
        joblib.dump(self.model, f"{path}/anomaly_model.pkl")
        joblib.dump(self.scaler, f"{path}/scaler.pkl")
        joblib.dump(self.feature_names, f"{path}/feature_names.pkl")
    
    def load_model(self, path: str = "ml/artifacts/anomaly/") -> bool:
        """Load pre-trained anomaly detection model"""
        try:
            self.model = joblib.load(f"{path}/anomaly_model.pkl")
            self.scaler = joblib.load(f"{path}/scaler.pkl")
            self.feature_names = joblib.load(f"{path}/feature_names.pkl")
            self.is_trained = True
            return True
        except Exception as e:
            print(f"Failed to load anomaly model: {e}")
            return False

# Global instance
anomaly_detector = AnomalyDetector()