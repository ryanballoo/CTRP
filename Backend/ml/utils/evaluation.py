"""
Model Evaluation Utilities
==========================

Common evaluation functions for ML models
"""

import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from typing import Dict, List, Any

def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray = None) -> Dict[str, float]:
    """Calculate standard classification metrics"""
    metrics = {
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred, average='weighted', zero_division=0),
        'recall': recall_score(y_true, y_pred, average='weighted', zero_division=0),
        'f1_score': f1_score(y_true, y_pred, average='weighted', zero_division=0)
    }
    
    if y_prob is not None:
        try:
            metrics['roc_auc'] = roc_auc_score(y_true, y_prob)
        except ValueError:
            metrics['roc_auc'] = 0.0
    
    return metrics

def evaluate_model_performance(model, X_test: np.ndarray, y_test: np.ndarray) -> Dict[str, float]:
    """Evaluate model performance on test data"""
    y_pred = model.predict(X_test)
    
    try:
        y_prob = model.predict_proba(X_test)[:, 1]
    except:
        y_prob = None
    
    return calculate_metrics(y_test, y_pred, y_prob)

class ModelEvaluator:
    """Model evaluation utilities class"""
    
    @staticmethod
    def calculate_metrics(y_true, y_pred, y_prob=None):
        return calculate_metrics(y_true, y_pred, y_prob)
    
    @staticmethod
    def evaluate_model_performance(model, X_test, y_test):
        return evaluate_model_performance(model, X_test, y_test)