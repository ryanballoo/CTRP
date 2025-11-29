#!/usr/bin/env python
"""
Train Anomaly Detection Model (Unsupervised Outlier Detection)
Detect unusual behavior patterns in employee training data
"""

import importlib.util
import sys
import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report
import joblib

# Load Mongo connection
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "database", "models", "mongoConnection.py"))
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule
spec.loader.exec_module(mongoModule)
db = mongoModule.db

# Fetch user data
users = list(db["users"].find(
    {"organizationID": "ORG-9E12E50C0B", "role": "EMPLOYEE"}, 
    {
        "_id": 0,
        "userID": 1,
        "failed_simulations": 1,
        "total_simulations": 1,
        "avg_response_time": 1,
        "avg_sessions_per_week": 1,
        "avg_session_duration": 1,
        "login_consistency": 1,
        "missed_trainings": 1,
        "feedback_participation_rate": 1,
        "days_since_training": 1,
        "click_through_rate": 1,
        "no_of_failed_quizzes": 1,
        "no_of_quizzes_passed": 1,
        "is_high_risk": 1
    }
))

df = pd.DataFrame(users)
print(f"Loaded {len(df)} employees for Anomaly Detection training")
print(df.head())

# Prepare features
X = df.drop(columns=["is_high_risk", "userID"])
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train anomaly detection model
# contamination=0.1 means we expect ~10% of data to be anomalies
isolation_forest = IsolationForest(contamination=0.1, random_state=42)
anomaly_labels = isolation_forest.fit_predict(X_scaled)

# Convert to binary (1 = normal, -1 = anomaly -> 0 = normal, 1 = anomaly)
anomaly_binary = (anomaly_labels == -1).astype(int)
df["is_anomaly"] = anomaly_binary

print(f"\nAnomaly Detection Results:")
print(f"Normal employees: {sum(anomaly_binary == 0)}")
print(f"Anomalous employees: {sum(anomaly_binary == 1)}")
print(f"Anomaly rate: {sum(anomaly_binary) / len(df) * 100:.1f}%")

# Analyze anomalies
if sum(anomaly_binary) > 0:
    print(f"\nAnomalous Employee Characteristics:")
    anomalous_users = df[df["is_anomaly"] == 1]
    normal_users = df[df["is_anomaly"] == 0]
    
    print(f"Anomalous vs Normal:")
    print(f"  Failed simulations: {anomalous_users['failed_simulations'].mean():.1f} vs {normal_users['failed_simulations'].mean():.1f}")
    print(f"  Response time: {anomalous_users['avg_response_time'].mean():.1f} vs {normal_users['avg_response_time'].mean():.1f}")
    print(f"  Click-through rate: {anomalous_users['click_through_rate'].mean():.2f} vs {normal_users['click_through_rate'].mean():.2f}")

# Save models
os.makedirs("ml/artifacts/anomaly", exist_ok=True)
joblib.dump(isolation_forest, "ml/artifacts/anomaly/anomaly_model.pkl")
joblib.dump(scaler, "ml/artifacts/anomaly/anomaly_scaler.pkl")
print("✅ Anomaly detection model saved as ml/artifacts/anomaly/anomaly_model.pkl")

# Save anomaly results to CSV file
anomaly_scores = isolation_forest.decision_function(X_scaled)
results_data = []

for idx, row in df.iterrows():
    results_data.append({
        'userID': row['userID'],
        'anomaly_score': round(float(anomaly_scores[idx]), 3),
        'is_anomaly': int(row['is_anomaly']),
        'failed_simulations': row['failed_simulations'],
        'click_through_rate': row['click_through_rate']
    })

results_df = pd.DataFrame(results_data)
results_df.to_csv('ml/artifacts/anomaly/anomaly_results.csv', index=False)
print("Results saved to ml/artifacts/anomaly/anomaly_results.csv")

print("✅ Anomaly Detection Model Training Complete!")