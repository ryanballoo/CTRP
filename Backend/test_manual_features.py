#!/usr/bin/env python
"""
Test ML model with manual feature data to predict risk levels.
"""

import joblib
import pandas as pd

# Load trained model
model = joblib.load("ml/artifacts/risk_scoring/risk_scoring_model.pkl")
print("Loaded ML model")

# Define test cases with manual features
test_cases = [
    {
        "name": "Low Risk Employee",
        "avg_response_time": 15.0,
        "avg_session_duration": 90.0,
        "avg_sessions_per_week": 8.0,
        "click_through_rate": 0.1,
        "days_since_training": 30,
        "failed_simulations": 1,
        "feedback_participation_rate": 0.9,
        "login_consistency": 0.95,
        "missed_trainings": 0,
        "no_of_failed_quizzes": 0,
        "no_of_quizzes_passed": 9,
        "total_simulations": 15
    },
    {
        "name": "Medium Risk Employee", 
        "avg_response_time": 50.0,
        "avg_session_duration": 45.0,
        "avg_sessions_per_week": 3.5,
        "click_through_rate": 0.3,
        "days_since_training": 150,
        "failed_simulations": 4,
        "feedback_participation_rate": 0.6,
        "login_consistency": 0.7,
        "missed_trainings": 2,
        "no_of_failed_quizzes": 2,
        "no_of_quizzes_passed": 5,
        "total_simulations": 12
    },
    {
        "name": "High Risk Employee",
        "avg_response_time": 100.0,
        "avg_session_duration": 20.0,
        "avg_sessions_per_week": 1.0,
        "click_through_rate": 0.45,
        "days_since_training": 300,
        "failed_simulations": 8,
        "feedback_participation_rate": 0.2,
        "login_consistency": 0.3,
        "missed_trainings": 4,
        "no_of_failed_quizzes": 5,
        "no_of_quizzes_passed": 1,
        "total_simulations": 10
    }
]

# Test each case
for case in test_cases:
    name = case.pop("name")
    
    # Create feature vector in correct order
    features = pd.DataFrame([case])
    
    # Make prediction
    prediction = model.predict(features)[0]
    probabilities = model.predict_proba(features)[0]
    
    # Convert to risk level
    high_risk_prob = probabilities[1]
    if high_risk_prob >= 0.7:
        risk_level = "HIGH"
    elif high_risk_prob >= 0.3:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"
    
    print(f"\n{name}:")
    print(f"  Risk Level: {risk_level}")
    print(f"  Risk Score: {high_risk_prob:.3f}")
    print(f"  Probabilities: [Low: {probabilities[0]:.3f}, High: {probabilities[1]:.3f}]")