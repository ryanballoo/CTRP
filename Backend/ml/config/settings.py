"""
ML Settings Configuration
=========================

Central configuration for all ML components
"""

import os
from typing import Dict, Any

class MLSettings:
    """ML configuration settings"""
    
    # Model Paths
    MODEL_ARTIFACTS_PATH = "ml/artifacts/"
    RISK_SCORING_PATH = "ml/artifacts/risk_scoring/"
    CLUSTERING_PATH = "ml/artifacts/clustering/"
    ANOMALY_PATH = "ml/artifacts/anomaly/"
    NLP_PATH = "ml/artifacts/nlp/"
    
    # MLflow Configuration
    MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    MLFLOW_EXPERIMENT_NAME = "cybernest_ml"
    
    # Redis Configuration for Caching
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB = int(os.getenv("REDIS_ML_DB", 1))
    
    # Training Configuration
    CROSS_VALIDATION_FOLDS = 5
    TEST_SIZE = 0.2
    RANDOM_STATE = 42
    
    # Risk Scoring Thresholds
    RISK_THRESHOLDS = {
        'LOW': 0.4,
        'MEDIUM': 0.7,
        'HIGH': 1.0
    }
    
    # Anomaly Detection Sensitivity
    ANOMALY_CONTAMINATION = 0.1  # Expected percentage of anomalies
    
    # NLP Configuration
    MAX_EMAIL_LENGTH = 1000
    MIN_EMAIL_LENGTH = 50
    SUPPORTED_LANGUAGES = ['en']
    
    # Retraining Configuration
    RETRAIN_SCHEDULE = "weekly"  # weekly, daily, or manual
    DRIFT_THRESHOLD = 0.05  # Model performance degradation threshold
    MIN_TRAINING_SAMPLES = 100
    
    # Feature Engineering
    FEATURE_SELECTION_THRESHOLD = 0.01  # Minimum feature importance
    HANDLE_MISSING_VALUES = "median"  # median, mean, or drop
    
    # Bias and Fairness
    PROTECTED_ATTRIBUTES = ['department', 'role', 'seniority']
    FAIRNESS_THRESHOLD = 0.1  # Maximum allowed bias
    
    # API Configuration
    MAX_BATCH_SIZE = 1000
    CACHE_TTL = 3600  # Cache time-to-live in seconds
    
    @classmethod
    def get_model_config(cls, model_type: str) -> Dict[str, Any]:
        """Get configuration for specific model type"""
        configs = {
            'risk_scoring': {
                'ensemble_weights': {'logistic': 0.3, 'xgboost': 0.4, 'lightgbm': 0.3},
                'cv_folds': cls.CROSS_VALIDATION_FOLDS,
                'scoring_metric': 'roc_auc'
            },
            'clustering': {
                'n_clusters_range': (2, 10),
                'eps_range': (0.1, 1.0),
                'min_samples': 5
            },
            'anomaly': {
                'contamination': cls.ANOMALY_CONTAMINATION,
                'n_estimators': 100,
                'random_state': cls.RANDOM_STATE
            },
            'nlp': {
                'max_length': cls.MAX_EMAIL_LENGTH,
                'min_length': cls.MIN_EMAIL_LENGTH,
                'model_name': 'bert-base-uncased',
                'generation_temperature': 0.7
            }
        }
        return configs.get(model_type, {})
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories for ML artifacts"""
        directories = [
            cls.MODEL_ARTIFACTS_PATH,
            cls.RISK_SCORING_PATH,
            cls.CLUSTERING_PATH,
            cls.ANOMALY_PATH,
            cls.NLP_PATH
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)