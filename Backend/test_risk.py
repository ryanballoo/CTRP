#!/usr/bin/env python
"""
Test Risk Scoring Model for employees in ORG-9E12E50C0B.

- Loads trained RandomForestClassifier.
- Ensures features are in correct order.
- Predicts risk level and multi-class probabilities.
- Saves predictions to MongoDB.
"""

import importlib.util
import os
import sys
import pandas as pd
import joblib
from sklearn.preprocessing import LabelEncoder

# ---- Load MongoDB connection ----
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), 
                                         "database", "models", "mongoConnection.py"))
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule
spec.loader.exec_module(mongoModule)
db = mongoModule.db
collection = db["users"]

# ---- Load trained model ----
model_path = "ml/artifacts/risk_scoring/risk_scoring_model.pkl"
model = joblib.load(model_path)
print(f"Loaded model from {model_path}")

# ---- Define feature columns exactly as the model expects ----
# Order must match model.feature_names_in_ (alphabetical order)
feature_cols = [
    "avg_response_time",
    "avg_session_duration", 
    "avg_sessions_per_week",
    "click_through_rate",
    "days_since_training",
    "failed_simulations",
    "feedback_participation_rate",
    "login_consistency",
    "missed_trainings",
    "no_of_failed_quizzes",
    "no_of_quizzes_passed",
    "total_simulations"
]

# ---- Fetch employees to test ----
employees = list(collection.find({"organizationID": "ORG-9E12E50C0B", "role": "EMPLOYEE"}))
df = pd.DataFrame(employees)
print(f"Found {len(df)} employees to test.")

# ---- Ensure features exist and are in correct order ----
for col in feature_cols:
    if col not in df.columns:
        df[col] = 0.0  # fallback if missing

X = df[feature_cols].copy()  # preserves order

# ---- Predict ----
y_pred = model.predict(X)
y_proba = model.predict_proba(X)  # multi-class probabilities

# ---- Map decimal risk score to risk level ----
risk_levels = []
risk_scores = []
for probs in y_proba:
    # Binary classification: probs[0] = not high risk, probs[1] = high risk
    high_risk_prob = probs[1]  # Probability of being high risk
    risk_scores.append(high_risk_prob)
    
    if high_risk_prob >= 0.7:
        risk_levels.append("HIGH")
    elif high_risk_prob >= 0.3:
        risk_levels.append("MEDIUM")
    else:
        risk_levels.append("LOW")

# ---- Save predictions to MongoDB and print summary ----
correct_binary = 0
for idx, row in df.iterrows():
    user_id = row.get("userID", row.get("_id"))
    actual = row.get("is_high_risk", 0)
    predicted = 1 if risk_levels[idx] == "HIGH" else 0
    if actual == predicted:
        correct_binary += 1
    
    # Save predictions
    collection.update_one(
        {"_id": row["_id"]},
        {"$set": {
            "predicted_risk_level": risk_levels[idx],
            "risk_score": round(risk_scores[idx], 3),
            "risk_proba": [round(y_proba[idx][0], 3), round(y_proba[idx][1], 3)]
        }}
    )
    
    # Print first 10 employees
    if idx < 10:
        print(f"Updated {row.get('email','unknown')}: "
              f"risk={risk_levels[idx]}, score={risk_scores[idx]:.3f}, "
              f"probs=[{y_proba[idx][0]:.3f}, {y_proba[idx][1]:.3f}], actual={actual}")

binary_acc = correct_binary / len(df)
print(f"\nPredictions saved to MongoDB with multi-class probabilities!")
print(f"Binary HIGH-risk accuracy: {binary_acc*100:.1f}%")
