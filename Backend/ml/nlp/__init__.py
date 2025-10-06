"""
NLP Module for CyberNest
========================

Natural Language Processing capabilities for simulation generation
"""

# Optional imports - may fail if transformers not installed
try:
    from .generator import SimulationEmailGenerator
    from .difficulty_scaler import DifficultyScaler
    from .feedback_loop import FeedbackRecorder
    from .utils import EmailCleaner
    
    __all__ = [
        'SimulationEmailGenerator',
        'DifficultyScaler', 
        'FeedbackRecorder',
        'EmailCleaner'
    ]
except ImportError as e:
    # NLP dependencies not available
    __all__ = []
    import warnings
    warnings.warn(f"NLP module not available: {e}")