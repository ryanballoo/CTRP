#!/usr/bin/env python
"""
Train Risk Scoring Model (Supervised Classification)
Predict whether an employee is "high risk" (is_high_risk = 1)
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
print(f"Loaded {len(df)} employees for Risk Scoring training")
print(df.head())

# Split features and labels
X = df.drop(columns=["is_high_risk", "userID"])
y = df["is_high_risk"]

# Split train-test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
print(f"\nAccuracy: {accuracy_score(y_test, y_pred):.3f}")
print(classification_report(y_test, y_pred))

# Save trained model
os.makedirs("ml/artifacts/risk_scoring", exist_ok=True)
joblib.dump(model, "ml/artifacts/risk_scoring/risk_scoring_model.pkl")
print("✅ Model saved as ml/artifacts/risk_scoring/risk_scoring_model.pkl")

# Save predictions to MongoDB with terminal output
print("\nSaving predictions to MongoDB...")
correct_predictions = 0
total_predictions = 0

for idx, row in df.iterrows():
    user_features = row.drop(['is_high_risk', 'userID']).values.reshape(1, -1)
    predicted_risk = int(model.predict(user_features)[0])
    risk_probability = model.predict_proba(user_features)[0][1]
    actual_risk = int(row['is_high_risk'])
    
    # Validate prediction
    is_correct = (predicted_risk == actual_risk)
    if is_correct:
        correct_predictions += 1
    total_predictions += 1
    
    # Show first 10 results on terminal
    if idx < 10:
        status = "CORRECT" if is_correct else "WRONG"
        print(f"User {row['userID']}: Actual={actual_risk}, Predicted={predicted_risk}, Prob={risk_probability:.3f} {status}")
    
    # Update MongoDB
    db.users.update_one(
        {"userID": row["userID"]},
        {"$set": {
            "predicted_risk": predicted_risk,
            "risk_probability": round(risk_probability, 3)
        }}
    )

# Show validation summary
accuracy = correct_predictions / total_predictions
print(f"\nValidation Summary:")
print(f"Correct predictions: {correct_predictions}/{total_predictions}")
print(f"Overall accuracy: {accuracy:.3f} ({accuracy*100:.1f}%)")

print("✅ Risk Scoring Model Training Complete!")