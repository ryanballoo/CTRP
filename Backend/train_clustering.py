#!/usr/bin/env python
"""
Train Clustering Model (Unsupervised Behavior Grouping)
Find groups of similar employees based on behavior patterns
"""

import importlib.util
import sys
import os
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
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
print(f"Loaded {len(df)} employees for Clustering training")
print(df.head())

# Prepare features (no labels for clustering)
X = df.drop(columns=["is_high_risk", "userID"])
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Train clustering model
kmeans = KMeans(n_clusters=3, random_state=42)
clusters = kmeans.fit_predict(X_scaled)

df["cluster"] = clusters
print("\nCluster distribution:")
print(df[["cluster"]].value_counts())

# Analyze clusters
print("\nCluster characteristics:")
for cluster in range(3):
    cluster_data = df[df["cluster"] == cluster]
    print(f"\nCluster {cluster} ({len(cluster_data)} employees):")
    print(f"  Average risk: {cluster_data['is_high_risk'].mean():.2f}")
    print(f"  Average failed simulations: {cluster_data['failed_simulations'].mean():.1f}")
    print(f"  Average response time: {cluster_data['avg_response_time'].mean():.1f}")
    print(f"  Average login consistency: {cluster_data['login_consistency'].mean():.2f}")

# Save models
os.makedirs("ml/artifacts/clustering", exist_ok=True)
joblib.dump(kmeans, "ml/artifacts/clustering/clustering_model.pkl")
joblib.dump(scaler, "ml/artifacts/clustering/clustering_scaler.pkl")
print("✅ Clustering model saved as ml/artifacts/clustering/clustering_model.pkl")

# Save results to CSV file
results_df = df[['userID', 'cluster', 'is_high_risk', 'failed_simulations', 'avg_response_time']]
results_df.to_csv('ml/artifacts/clustering/clustering_results.csv', index=False)
print("Results saved to ml/artifacts/clustering/clustering_results.csv")

print("✅ Clustering Model Training Complete!")