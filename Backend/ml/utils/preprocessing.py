"""
Data Preprocessing Utilities
============================

Common preprocessing functions for ML pipeline
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder
from typing import Dict, List, Tuple, Any

def clean_user_data(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """Clean and validate user data"""
    cleaned = {}
    
    # Handle missing values
    for key, value in user_data.items():
        if value is None or (isinstance(value, str) and value.strip() == ""):
            cleaned[key] = 0
        else:
            cleaned[key] = value
    
    return cleaned

def normalize_features(features: np.ndarray) -> np.ndarray:
    """Normalize features using StandardScaler"""
    scaler = StandardScaler()
    return scaler.fit_transform(features)

def encode_categorical(data: pd.DataFrame, categorical_columns: List[str]) -> pd.DataFrame:
    """Encode categorical variables"""
    encoded_data = data.copy()
    
    for col in categorical_columns:
        if col in encoded_data.columns:
            le = LabelEncoder()
            encoded_data[col] = le.fit_transform(encoded_data[col].astype(str))
    
    return encoded_data

def handle_outliers(data: np.ndarray, method: str = 'iqr') -> np.ndarray:
    """Remove or cap outliers"""
    if method == 'iqr':
        Q1 = np.percentile(data, 25)
        Q3 = np.percentile(data, 75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        return np.clip(data, lower_bound, upper_bound)
    
    return data

class DataPreprocessor:
    """Data preprocessing utilities class"""
    
    @staticmethod
    def clean_user_data(user_data):
        return clean_user_data(user_data)
    
    @staticmethod
    def normalize_features(features):
        return normalize_features(features)
    
    @staticmethod
    def encode_categorical(data, categorical_columns):
        return encode_categorical(data, categorical_columns)
    
    @staticmethod
    def handle_outliers(data, method='iqr'):
        return handle_outliers(data, method)