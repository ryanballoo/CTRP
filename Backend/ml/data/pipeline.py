"""
Data Pipeline
=============

Data processing pipeline for ML models
"""

import pandas as pd
from typing import Dict, List, Any

class DataPipeline:
    """Data processing pipeline"""
    
    def __init__(self):
        pass
    
    def process_data(self, data: List[Dict[str, Any]]) -> pd.DataFrame:
        """Process raw data for ML models"""
        return pd.DataFrame(data)

class MLDataPipeline(DataPipeline):
    """ML-specific data pipeline"""
    
    def __init__(self):
        super().__init__()
    
    def prepare_training_data(self, data: List[Dict[str, Any]]) -> pd.DataFrame:
        """Prepare data for ML training"""
        return self.process_data(data)

data_pipeline = DataPipeline()
ml_data_pipeline = MLDataPipeline()