#!/usr/bin/env python
"""
Train 3-class Risk Scoring Model (LOW/MEDIUM/HIGH)
"""

import importlib.util
import sys
import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

# Load Mongo connection
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "database", "models", "mongoConnection.py"))
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule
spec.loader.exec_module(mongoModule)
db = mongoModule.db

# Fetch user data with risk_level as target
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
        "risk_level": 1
    }
))

df = pd.DataFrame(users)
print(f"Loaded {len(df)} employees for 3-class Risk Scoring training")

# Split features and labels
X = df.drop(columns=["risk_level", "userID"])
y = df["risk_level"]

print(f"Class distribution: {y.value_counts().to_dict()}")

# Split train-test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print(f"\nAccuracy: {accuracy_score(y_test, y_pred):.3f}")
print(classification_report(y_test, y_pred))

# Save trained model and feature names
os.makedirs("ml/artifacts/risk_scoring", exist_ok=True)
joblib.dump(model, "ml/artifacts/risk_scoring/risk_scoring_model.pkl")
joblib.dump(X.columns.tolist(), "ml/artifacts/risk_scoring/feature_names.pkl")
print("3-class model saved as ml/artifacts/risk_scoring/risk_scoring_model.pkl")
print(f"Feature order: {X.columns.tolist()}")