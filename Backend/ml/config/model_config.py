"""
Model Configuration
==================

Configuration settings for individual ML models
"""

# Risk Scoring Model Configuration
RISK_SCORING_CONFIG = {
    'ensemble_weights': {
        'logistic': 0.3,
        'xgboost': 0.4,
        'lightgbm': 0.3
    },
    'cv_folds': 5,
    'scoring_metric': 'roc_auc',
    'hyperparameters': {
        'logistic': {
            'C': [0.1, 1.0, 10.0],
            'max_iter': [1000]
        },
        'xgboost': {
            'n_estimators': [100, 200],
            'max_depth': [3, 6],
            'learning_rate': [0.1, 0.2]
        },
        'lightgbm': {
            'n_estimators': [100, 200],
            'max_depth': [3, 6],
            'learning_rate': [0.1, 0.2]
        }
    }
}

# Clustering Model Configuration
CLUSTERING_CONFIG = {
    'kmeans': {
        'n_clusters_range': (2, 10),
        'random_state': 42
    },
    'dbscan': {
        'eps_range': (0.1, 1.0),
        'min_samples_range': (2, 10)
    }
}

class ModelConfig:
    """Model configuration class"""
    
    @staticmethod
    def get_risk_scoring_config():
        return RISK_SCORING_CONFIG
    
    @staticmethod
    def get_clustering_config():
        return CLUSTERING_CONFIG