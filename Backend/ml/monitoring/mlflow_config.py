"""
MLflow Configuration and Setup
==============================

Centralized MLflow configuration for experiment tracking and model registry
"""

import mlflow
import mlflow.sklearn
import mlflow.tensorflow
import os
from typing import Dict, Any, Optional
from ..config.settings import MLSettings
from ..config.model_config import RISK_SCORING_CONFIG, CLUSTERING_CONFIG

class MLflowManager:
    """MLflow experiment tracking and model registry manager"""
    
    def __init__(self):
        self.tracking_uri = MLSettings.MLFLOW_TRACKING_URI
        self.experiment_name = MLSettings.MLFLOW_EXPERIMENT_NAME
        self._setup_mlflow()
    
    def _setup_mlflow(self):
        """Initialize MLflow tracking"""
        mlflow.set_tracking_uri(self.tracking_uri)
        
        # Create experiment if it doesn't exist
        try:
            experiment = mlflow.get_experiment_by_name(self.experiment_name)
            if experiment is None:
                mlflow.create_experiment(self.experiment_name)
            mlflow.set_experiment(self.experiment_name)
        except Exception as e:
            print(f"MLflow setup warning: {e}")
    
    def start_run(self, run_name: str, tags: Optional[Dict[str, str]] = None) -> str:
        """Start a new MLflow run"""
        run = mlflow.start_run(run_name=run_name, tags=tags or {})
        return run.info.run_id
    
    def log_model_metrics(self, metrics: Dict[str, float], step: Optional[int] = None):
        """Log model performance metrics"""
        for metric_name, value in metrics.items():
            mlflow.log_metric(metric_name, value, step=step)
    
    def log_model_params(self, params: Dict[str, Any]):
        """Log model hyperparameters"""
        mlflow.log_params(params)
    
    def log_sklearn_model(self, model, model_name: str, signature=None):
        """Log scikit-learn model"""
        mlflow.sklearn.log_model(
            sk_model=model,
            artifact_path=model_name,
            signature=signature
        )
    
    def log_tensorflow_model(self, model, model_name: str, signature=None):
        """Log TensorFlow model"""
        mlflow.tensorflow.log_model(
            tf_saved_model_dir=model,
            tf_meta_graph_tags=None,
            tf_signature_def_key=None,
            artifact_path=model_name,
            signature=signature
        )
    
    def register_model(self, model_uri: str, model_name: str, version_description: str = ""):
        """Register model in MLflow model registry"""
        try:
            result = mlflow.register_model(
                model_uri=model_uri,
                name=model_name,
                tags={"version_description": version_description}
            )
            return result.version
        except Exception as e:
            print(f"Model registration failed: {e}")
            return None
    
    def load_model(self, model_name: str, version: str = "latest"):
        """Load model from MLflow registry"""
        try:
            if version == "latest":
                model_uri = f"models:/{model_name}/Latest"
            else:
                model_uri = f"models:/{model_name}/{version}"
            
            return mlflow.sklearn.load_model(model_uri)
        except Exception as e:
            print(f"Model loading failed: {e}")
            return None
    
    def compare_models(self, run_ids: list, metrics: list = None) -> Dict:
        """Compare multiple model runs"""
        if metrics is None:
            metrics = ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc']
        
        comparison_data = {}
        
        for run_id in run_ids:
            run = mlflow.get_run(run_id)
            comparison_data[run_id] = {
                'run_name': run.data.tags.get('mlflow.runName', run_id),
                'metrics': {metric: run.data.metrics.get(metric, 0) for metric in metrics},
                'params': run.data.params,
                'start_time': run.info.start_time,
                'end_time': run.info.end_time
            }
        
        return comparison_data
    
    def get_best_model(self, metric_name: str = 'roc_auc', ascending: bool = False):
        """Get the best performing model based on a metric"""
        experiment = mlflow.get_experiment_by_name(self.experiment_name)
        runs = mlflow.search_runs(
            experiment_ids=[experiment.experiment_id],
            order_by=[f"metrics.{metric_name} {'ASC' if ascending else 'DESC'}"]
        )
        
        if len(runs) > 0:
            best_run = runs.iloc[0]
            return {
                'run_id': best_run.run_id,
                'metrics': {col.replace('metrics.', ''): best_run[col] 
                           for col in runs.columns if col.startswith('metrics.')},
                'params': {col.replace('params.', ''): best_run[col] 
                          for col in runs.columns if col.startswith('params.')}
            }
        return None

class ModelConfig:
    """Model configuration class"""
    
    @staticmethod
    def get_risk_scoring_config():
        return RISK_SCORING_CONFIG
    
    @staticmethod
    def get_clustering_config():
        return CLUSTERING_CONFIG

# Global MLflow manager instance
mlflow_manager = MLflowManager()