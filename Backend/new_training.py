#!/usr/bin/env python
"""
Train Multi-Class Risk Scoring Model
Predicts employee risk levels: LOW, MEDIUM, HIGH
Uses risk_score & soft probabilities from seeding script.
"""

import importlib.util
import os
import sys
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

# ---- Load Mongo connection ----
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__), "database", "models", "mongoConnection.py"))
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule
spec.loader.exec_module(mongoModule)
db = mongoModule.db

# ---- Fetch employee data ----
users = list(db["users"].find(
    {"organizationID": "ORG-9E12E50C0B", "role": "EMPLOYEE"},
    {
        "_id": 0,
        "userID": 1,
        "failed_simulations": 1,
        "total_simulations": 1,
        "avg_response_time": 1,
        "total_sessions": 1,
        "avg_sessions_per_week": 1,
        "avg_session_duration": 1,
        "login_consistency": 1,
        "missed_trainings": 1,
        "feedback_participation_rate": 1,
        "days_since_training": 1,
        "click_through_rate": 1,
        "no_of_failed_quizzes": 1,
        "no_of_quizzes_passed": 1,
        "risk_level": 1,
        "risk_score": 1
    }
))

df = pd.DataFrame(users)
print(f"Loaded {len(df)} employees for multi-class risk training")
print(df.head())

# ---- Prepare features and labels ----
X = df.drop(columns=["risk_level", "risk_score", "userID"])
y = df["risk_level"]  # LOW / MEDIUM / HIGH

# Split train-test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# ---- Train RandomForest Classifier ----
model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

# ---- Evaluate ----
y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)

print(f"\nAccuracy: {accuracy_score(y_test, y_pred):.3f}")
print(classification_report(y_test, y_pred))

# ---- Save trained model ----
os.makedirs("ml/artifacts/risk_scoring", exist_ok=True)
model_path = "ml/artifacts/risk_scoring/risk_scoring_multiclass_model.pkl"
joblib.dump(model, model_path)
print(f"✅ Multi-class model saved as {model_path}")

# ---- Save predictions to MongoDB ----
print("\nSaving predictions with probabilities to MongoDB...")
classes = model.classes_
for idx, row in df.iterrows():
    features = row.drop(["risk_level", "risk_score", "userID"]).values.reshape(1, -1)
    predicted_class = model.predict(features)[0]
    predicted_proba = model.predict_proba(features)[0]

    # Build class-prob dictionary
    proba_dict = {cls: float(round(pred, 3)) for cls, pred in zip(classes, predicted_proba)}

    db.users.update_one(
        {"userID": row["userID"]},
        {"$set": {
            "predicted_risk": predicted_class,
            "predicted_probabilities": proba_dict
        }}
    )

    # Optional: print first 10 for validation
    if idx < 10:
        print(f"User {row['userID']}: Predicted={predicted_class}, Prob={predicted_proba}, Actual={row['risk_level']}")

print("✅ Predictions saved to MongoDB with multi-class probabilities!")
