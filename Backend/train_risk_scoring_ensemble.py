#!/usr/bin/env python
"""
Train Risk Scoring Ensemble Model
Predict whether an employee is "high risk" (is_high_risk = 1)
Ensemble: Logistic Regression + XGBoost + LightGBM
"""

import importlib.util
import sys
import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
import xgboost as xgb
import lightgbm as lgb
import joblib

# =====================
# Load Mongo connection
# =====================
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "database", "models", "mongoConnection.py"))
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule
spec.loader.exec_module(mongoModule)
db = mongoModule.db

# =====================
# Load employee data
# =====================
users_collection = db["users"]
training_data = list(users_collection.find(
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

df = pd.DataFrame(training_data)
print(f"Loaded {len(df)} employees for Risk Scoring Ensemble training")

# =====================
# Prepare features & labels
# =====================
X = df.drop(columns=["is_high_risk", "userID"])
y = df["is_high_risk"]

# Split train-test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# =====================
# Define ensemble models
# =====================
models = {
    "logistic": LogisticRegression(random_state=42, max_iter=500),
    "xgboost": xgb.XGBClassifier(random_state=42, use_label_encoder=False, eval_metric="logloss"),
    "lightgbm": lgb.LGBMClassifier(random_state=42)
}
weights = {"logistic": 0.3, "xgboost": 0.4, "lightgbm": 0.3}

# =====================
# Train models
# =====================
print("\nTraining ensemble models...")
for name, model in models.items():
    model.fit(X_train_scaled, y_train)
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring="roc_auc")
    print(f"{name} CV AUC: mean={cv_scores.mean():.3f}, std={cv_scores.std():.3f}")

# =====================
# Ensemble predictions
# =====================
def ensemble_predict(X_scaled):
    preds = {}
    for name, model in models.items():
        proba = model.predict_proba(X_scaled)[:, 1]
        preds[name] = proba
    # Weighted average
    ensemble_score = sum(preds[name] * weights[name] for name in preds.keys())
    return ensemble_score

y_pred_ensemble = ensemble_predict(X_test_scaled)
# Convert to binary prediction using 0.5 threshold
y_pred_binary = (y_pred_ensemble >= 0.5).astype(int)

# =====================
# Evaluate ensemble
# =====================
from sklearn.metrics import accuracy_score, classification_report

accuracy = accuracy_score(y_test, y_pred_binary)
print(f"\nEnsemble Accuracy: {accuracy:.3f}")
print("Classification Report:\n", classification_report(y_test, y_pred_binary))

# =====================
# Save models & scaler
# =====================
save_dir = "ml/artifacts/risk_scoring"
os.makedirs(save_dir, exist_ok=True)

for name, model in models.items():
    joblib.dump(model, os.path.join(save_dir, f"{name}_model.pkl"))
joblib.dump(scaler, os.path.join(save_dir, "scaler.pkl"))
joblib.dump(list(X.columns), os.path.join(save_dir, "feature_names.pkl"))
joblib.dump(weights, os.path.join(save_dir, "weights.pkl"))

print(f"\n✅ All ensemble models, scaler, feature names, and weights saved to {save_dir}")
print("✅ Risk Scoring Ensemble Training Complete!")