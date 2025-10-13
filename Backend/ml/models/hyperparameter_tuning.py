"""
Hyperparameter Tuning for Risk Scoring Models
==============================================

Advanced hyperparameter optimization with grid search and Bayesian optimization
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.metrics import make_scorer, roc_auc_score
import mlflow
from typing import Dict, Any, List
from .risk_scoring import RiskScoringEnsemble

class HyperparameterTuner:
    """Advanced hyperparameter tuning for risk scoring models"""
    
    def __init__(self):
        self.param_grids = {
            'logistic': {
                'C': [0.01, 0.1, 1.0, 10.0, 100.0],
                'penalty': ['l1', 'l2'],
                'solver': ['liblinear', 'saga'],
                'max_iter': [1000, 2000]
            },
            'xgboost': {
                'n_estimators': [50, 100, 200, 300],
                'max_depth': [3, 4, 5, 6, 8],
                'learning_rate': [0.01, 0.05, 0.1, 0.2],
                'subsample': [0.8, 0.9, 1.0],
                'colsample_bytree': [0.8, 0.9, 1.0],
                'reg_alpha': [0, 0.1, 0.5],
                'reg_lambda': [1, 1.5, 2]
            },
            'lightgbm': {
                'n_estimators': [50, 100, 200, 300],
                'max_depth': [3, 4, 5, 6, 8],
                'learning_rate': [0.01, 0.05, 0.1, 0.2],
                'subsample': [0.8, 0.9, 1.0],
                'colsample_bytree': [0.8, 0.9, 1.0],
                'reg_alpha': [0, 0.1, 0.5],
                'reg_lambda': [1, 1.5, 2],
                'num_leaves': [31, 50, 100]
            }
        }
    
    def tune_model(self, model, model_name: str, X_train: np.ndarray, y_train: np.ndarray, 
                   search_type: str = 'grid', n_iter: int = 50) -> Dict[str, Any]:
        """Tune hyperparameters for a single model"""
        
        param_grid = self.param_grids.get(model_name, {})
        if not param_grid:
            return {'best_params': {}, 'best_score': 0.0}
        
        # Choose search strategy
        if search_type == 'random':
            search = RandomizedSearchCV(
                model, 
                param_grid,
                n_iter=n_iter,
                cv=5,
                scoring='roc_auc',
                n_jobs=-1,
                random_state=42
            )
        else:  # grid search
            search = GridSearchCV(
                model,
                param_grid,
                cv=5,
                scoring='roc_auc',
                n_jobs=-1
            )
        
        # Perform search
        search.fit(X_train, y_train)
        
        return {
            'best_params': search.best_params_,
            'best_score': search.best_score_,
            'best_estimator': search.best_estimator_,
            'cv_results': search.cv_results_
        }
    
    def tune_ensemble(self, ensemble: RiskScoringEnsemble, training_data: List[Dict], 
                     target_column: str = 'is_high_risk') -> Dict[str, Any]:
        """Tune all models in the ensemble"""
        
        # Prepare data
        df = pd.DataFrame(training_data)
        X = df.drop([target_column, 'user_id'], axis=1, errors='ignore')
        y = df[target_column]
        
        # Scale features
        X_scaled = ensemble.scaler.fit_transform(X)
        ensemble.feature_names = X.columns.tolist()
        
        results = {}
        tuned_models = {}
        
        with mlflow.start_run(run_name="ensemble_hyperparameter_tuning"):
            
            for model_name, model in ensemble.models.items():
                with mlflow.start_run(run_name=f"{model_name}_tuning", nested=True):
                    
                    # Tune model
                    tuning_result = self.tune_model(model, model_name, X_scaled, y)
                    
                    # Log results
                    mlflow.log_params(tuning_result['best_params'])
                    mlflow.log_metric(f"{model_name}_best_cv_score", tuning_result['best_score'])
                    
                    # Store results
                    results[model_name] = tuning_result
                    tuned_models[model_name] = tuning_result['best_estimator']
            
            # Update ensemble with tuned models
            ensemble.models = tuned_models
            
            # Optimize ensemble weights
            self._optimize_ensemble_weights(ensemble, X_scaled, y, results)
            
            # Log ensemble weights
            mlflow.log_params(ensemble.weights)
            
            ensemble.is_trained = True
        
        return results
    
    def _optimize_ensemble_weights(self, ensemble: RiskScoringEnsemble, 
                                 X: np.ndarray, y: np.ndarray, results: Dict):
        """Optimize ensemble weights based on individual model performance"""
        
        # Performance-based weighting
        total_score = sum(results[name]['best_score'] for name in results.keys())
        
        for name in ensemble.weights.keys():
            if name in results:
                ensemble.weights[name] = results[name]['best_score'] / total_score
        
        # Normalize weights to sum to 1
        total_weight = sum(ensemble.weights.values())
        ensemble.weights = {k: v/total_weight for k, v in ensemble.weights.items()}

# Global tuner instance
hyperparameter_tuner = HyperparameterTuner()