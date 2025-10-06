"""
CyberNest ML Module
===================

Machine Learning components for Cybersecurity Training and Response Platform (CTRP)

Components:
- models: Risk scoring, clustering, anomaly detection, recommendations
- nlp: Email generation, content analysis, templates
- data: Pipeline, collectors, validators
- api: Django REST endpoints
- monitoring: MLflow, drift detection, metrics
- config: Model configurations and settings
- utils: Preprocessing, evaluation, explainability
"""

__version__ = "1.0.0"
__author__ = "CyberNest Team"

# Import main components for easy access
from .config.settings import MLSettings
from .utils.preprocessing import DataPreprocessor
from .utils.evaluation import ModelEvaluator
from .nlp.generator import SimulationEmailGenerator
from .nlp.difficulty_scaler import DifficultyScaler

__all__ = [
    'MLSettings',
    'DataPreprocessor', 
    'ModelEvaluator',
    'SimulationEmailGenerator',
    'DifficultyScaler'
]