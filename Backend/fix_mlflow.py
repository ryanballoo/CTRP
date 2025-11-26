#!/usr/bin/env python
"""Fix MLflow configuration for current user"""

import os
import mlflow

# Set MLflow tracking URI to current directory
current_dir = os.getcwd()
mlflow_dir = os.path.join(current_dir, "mlruns")

print(f"Setting MLflow tracking URI to: {mlflow_dir}")
mlflow.set_tracking_uri(f"file:///{mlflow_dir}")

# Create directory if it doesn't exist
os.makedirs(mlflow_dir, exist_ok=True)

print("MLflow configuration fixed!")
print(f"MLflow tracking URI: {mlflow.get_tracking_uri()}")