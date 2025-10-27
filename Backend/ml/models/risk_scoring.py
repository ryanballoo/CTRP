"""
Risk Scoring Models
===================

Multiple models for user risk assessment:
- Logistic Regression: Interpretable baseline
- XGBoost: High-performance gradient boosting  
- LightGBM: Fast, memory-efficient boosting
- Ensemble: Combined predictions for robustness
"""

import numpy as np
import pandas as pd
import logging
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score, GridSearchCV, train_test_split
from sklearn.metrics import classification_report, roc_auc_score, precision_recall_curve
import xgboost as xgb
import lightgbm as lgb
import joblib
import mlflow
import mlflow.sklearn
from typing import Dict, List, Tuple, Optional
from ..config.settings import MLSettings
from database.models.users import users as user_repo
from database.models.risk_scores import risk_scores as risk_repo

logger = logging.getLogger(__name__)

class RiskScoringEnsemble:
    """Ensemble of risk scoring models with MLflow tracking"""
    
    def __init__(self):
        self.models = {
            'logistic': LogisticRegression(random_state=42),
            'xgboost': xgb.XGBClassifier(random_state=42),
            'lightgbm': lgb.LGBMClassifier(random_state=42)
        }
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = []
        self.weights = {'logistic': 0.3, 'xgboost': 0.4, 'lightgbm': 0.3}
        
    def extract_features(self, user_data: Dict) -> np.ndarray:
        """Extract standardized features for risk prediction (12 features)"""
        features = {
            'failed_simulations': user_data.get('failed_simulations', 0),
            'total_simulations': user_data.get('total_simulations', 0),
            'avg_response_time': user_data.get('avg_response_time', 0),
            'avg_sessions_per_week': user_data.get('avg_sessions_per_week', 0),
            'avg_session_duration': user_data.get('avg_session_duration', 0),
            'login_consistency': user_data.get('login_consistency', 0),
            'missed_trainings': user_data.get('missed_trainings', 0),
            'feedback_participation_rate': user_data.get('feedback_participation_rate', 0),
            'days_since_training': user_data.get('days_since_training', 999),
            'click_through_rate': user_data.get('click_through_rate', 0),
            'no_of_failed_quizzes': user_data.get('no_of_failed_quizzes', 0),
            'no_of_quizzes_passed': user_data.get('no_of_quizzes_passed', 0)
        }
        
        if not self.feature_names:
            self.feature_names = list(features.keys())
        return np.array(list(features.values())).reshape(1, -1)
    
    def _calculate_success_rate(self, user_data: Dict) -> float:
        """Calculate simulation success rate"""
        total = user_data.get('total_simulations', 0)
        failed = user_data.get('failed_simulations', 0)
        return (total - failed) / total if total > 0 else 0.5
    
    def _get_department_avg_risk(self, user_id: str) -> float:
        """Calculate average risk score for user's department from database"""
        user = user_repo.get_user_by_userID(user_id)
        if not user or not user.get('department'):
            return 0.5
        
        dept_users = user_repo.list_by_department(user['department'])
        if not dept_users:
            return 0.5
        
        dept_risks = []
        for dept_user in dept_users:
            user_risks = risk_repo.get_risks_by_user(dept_user['userID'])
            if user_risks:
                avg_risk = np.mean([r.get('score', 0) for r in user_risks])
                dept_risks.append(avg_risk)
        
        return np.mean(dept_risks) / 100.0 if dept_risks else 0.5
    
    def train(self, training_data: List[Dict], target_column: str = 'is_high_risk') -> Dict:
        """Train all models with MLflow tracking"""
        
        with mlflow.start_run(run_name="risk_scoring_ensemble"):
            # Prepare data
            df = pd.DataFrame(training_data)
            
            # Extract features consistently
            feature_data = []
            for row in training_data:
                features = self.extract_features(row)[0]
                feature_data.append(features)
            
            X = np.array(feature_data)
            y = df[target_column]
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train each model
            results = {}
            for name, model in self.models.items():
                
                with mlflow.start_run(run_name=f"{name}_model", nested=True):
                    # Train model
                    model.fit(X_scaled, y)
                    
                    # Cross-validation
                    cv_scores = cross_val_score(model, X_scaled, y, cv=5, scoring='roc_auc')
                    
                    # Log metrics
                    mlflow.log_metric(f"{name}_cv_auc_mean", cv_scores.mean())
                    mlflow.log_metric(f"{name}_cv_auc_std", cv_scores.std())
                    
                    # Log model
                    mlflow.sklearn.log_model(model, f"{name}_model")
                    
                    results[name] = {
                        'cv_auc_mean': cv_scores.mean(),
                        'cv_auc_std': cv_scores.std()
                    }
            
            # Log ensemble metrics
            mlflow.log_params(self.weights)
            mlflow.log_param("feature_count", len(self.feature_names))
            mlflow.log_param("training_samples", len(training_data))
            
            self.is_trained = True
            return results
    
    def predict_risk(self, user_data: Dict) -> Dict:
        """Predict risk using optimized model or ensemble fallback"""
        if not self.is_trained:
            return {'risk_score': 0.5, 'risk_level': 'MEDIUM', 'confidence': 0.0}
        
        # Use optimized model if available
        if hasattr(self, 'optimized_model') and self.optimized_model is not None:
            features = self.extract_features(user_data)
            features_scaled = self.scaler.transform(features)
            
            # Skip feature selection - use features directly
            
            risk_proba = self.optimized_model.predict_proba(features_scaled)[0][1]
            ensemble_score = risk_proba
            confidence = max(risk_proba, 1 - risk_proba)
            predictions = {'optimized': risk_proba}
        else:
            # Fallback to original ensemble
            features = self.extract_features(user_data)
            features_scaled = self.scaler.transform(features)
            
            # Get predictions from all models
            predictions = {}
            for name, model in self.models.items():
                pred_proba = model.predict_proba(features_scaled)[0]
                predictions[name] = pred_proba[1] if len(pred_proba) > 1 else pred_proba[0]
            
            # Ensemble prediction (weighted average)
            ensemble_score = sum(
                predictions[name] * self.weights[name] 
                for name in predictions.keys()
            )
            
            # Calculate confidence (agreement between models)
            pred_values = list(predictions.values())
            confidence = 1.0 - (np.std(pred_values) / np.mean(pred_values)) if np.mean(pred_values) > 0 else 0.0
        
        # Determine risk level
        if ensemble_score >= 0.7:
            risk_level = "HIGH"
        elif ensemble_score >= 0.4:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            'risk_score': round(ensemble_score, 3),
            'risk_level': risk_level,
            'confidence': round(confidence, 3),
            'model_predictions': predictions,
            'feature_contributions': self._get_feature_importance(features_scaled[0])
        }
    
    def _get_feature_importance(self, features: np.ndarray) -> Dict:
        """Get feature importance for explainability"""
        if not self.feature_names:
            return {}
        
        # Use optimized model if available
        if hasattr(self, 'optimized_model') and self.optimized_model is not None:
            try:
                if hasattr(self.optimized_model, 'feature_importances_'):
                    importance = self.optimized_model.feature_importances_
                    return dict(zip(self.feature_names, importance.tolist()))
            except:
                pass
        
        # Fallback to feature magnitude for basic importance
        feature_importance = {name: abs(float(val)) for name, val in zip(self.feature_names, features)}
        total = sum(feature_importance.values())
        if total > 0:
            return {k: v/total for k, v in feature_importance.items()}
        
        return {}
    
    def save_models(self, path: str = "ml/artifacts/risk_scoring/"):
        """Save all trained models"""
        import os
        os.makedirs(path, exist_ok=True)
        
        for name, model in self.models.items():
            joblib.dump(model, f"{path}/{name}_model.pkl")
        
        joblib.dump(self.scaler, f"{path}/scaler.pkl")
        joblib.dump(self.feature_names, f"{path}/feature_names.pkl")
        joblib.dump(self.weights, f"{path}/weights.pkl")
    
    def load_models(self, path: str = "ml/artifacts/risk_scoring/") -> bool:
        """Load pre-trained models (prioritize optimized versions)"""
        import os
        try:
            # Try to load optimized models first
            model_files = [
                ("optimized_ensemble_model.pkl", "feature_scaler.pkl"),
                ("advanced_stacking_model.pkl", "advanced_scaler.pkl"),
                ("optimized_risk_model.pkl", "scaler.pkl")
            ]
            
            for model_file, scaler_file in model_files:
                if os.path.exists(f"{path}/{model_file}"):
                    self.optimized_model = joblib.load(f"{path}/{model_file}")
                    if os.path.exists(f"{path}/{scaler_file}"):
                        self.scaler = joblib.load(f"{path}/{scaler_file}")
                    
                    # Set feature names for 12-feature model
                    self.feature_names = [
                        'failed_simulations', 'total_simulations', 'avg_response_time',
                        'avg_sessions_per_week', 'avg_session_duration', 'login_consistency',
                        'missed_trainings', 'feedback_participation_rate', 'days_since_training',
                        'click_through_rate', 'no_of_failed_quizzes', 'no_of_quizzes_passed'
                    ]
                    
                    self.is_trained = True
                    print(f"Loaded optimized model: {model_file}")
                    return True
            
            # Fallback to individual models
            for name in self.models.keys():
                model_file = f"{path}/{name}_model.pkl"
                if os.path.exists(model_file):
                    self.models[name] = joblib.load(model_file)
            
            if os.path.exists(f"{path}/scaler.pkl"):
                self.scaler = joblib.load(f"{path}/scaler.pkl")
            if os.path.exists(f"{path}/feature_names.pkl"):
                self.feature_names = joblib.load(f"{path}/feature_names.pkl")
            if os.path.exists(f"{path}/weights.pkl"):
                self.weights = joblib.load(f"{path}/weights.pkl")
            
            self.is_trained = True
            return True
        except Exception as e:
            logger.debug(f"Failed to load models: {e}")
            return False

# Global instance for easy access
risk_scoring_ensemble = RiskScoringEnsemble()e}_model.pkl")
        
        joblib.dump(self.scaler, f"{path}/scaler.pkl")
        joblib.dump(self.feature_names, f"{path}/feature_names.pkl")
        joblib.dump(self.weights, f"{path}/weights.pkl")
    
    def load_models(self, path: str = "ml/artifacts/risk_scoring/") -> bool:
        """Load pre-trained models (prioritize optimized versions)"""
        import os
        try:
            # Try to load optimized models first
            model_files = [
                ("optimized_ensemble_model.pkl", "feature_scaler.pkl"),
                ("advanced_stacking_model.pkl", "advanced_scaler.pkl"),
                ("optimized_risk_model.pkl", "scaler.pkl")
            ]
            
            for model_file, scaler_file in model_files:
                if os.path.exists(f"{path}/{model_file}"):
                    self.optimized_model = joblib.load(f"{path}/{model_file}")
                    if os.path.exists(f"{path}/{scaler_file}"):
                        self.scaler = joblib.load(f"{path}/{scaler_file}")
                    
                    # Load feature selector if available
                    if os.path.exists(f"{path}/feature_selector.pkl"):
                        self.feature_selector = joblib.load(f"{path}/feature_selector.pkl")
                    
                    # Load selected features if available
                    if os.path.exists(f"{path}/selected_features.pkl"):
                        self.selected_features = joblib.load(f"{path}/selected_features.pkl")
                    
                    self.is_trained = True
                    print(f"Loaded optimized model: {model_file}")
                    return True
            
            # Fallback to individual models
            for name in self.models.keys():
                model_file = f"{path}/{name}_model.pkl"
                if os.path.exists(model_file):
                    self.models[name] = joblib.load(model_file)
            
            if os.path.exists(f"{path}/scaler.pkl"):
                self.scaler = joblib.load(f"{path}/scaler.pkl")
            if os.path.exists(f"{path}/feature_names.pkl"):
                self.feature_names = joblib.load(f"{path}/feature_names.pkl")
            if os.path.exists(f"{path}/weights.pkl"):
                self.weights = joblib.load(f"{path}/weights.pkl")
            
            self.is_trained = True
            return True
        except Exception as e:
            logger.debug(f"Failed to load models: {e}")
            return False

# Global instance for easy access
risk_scoring_ensemble = RiskScoringEnsemble()