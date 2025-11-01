#!/usr/bin/env python
"""
Validate Risk Scoring Model with Designed Test Cases
"""

import pandas as pd
import joblib
import numpy as np
from sklearn.metrics import accuracy_score, classification_report

# Load trained model and feature names
model = joblib.load("ml/artifacts/risk_scoring/risk_scoring_model.pkl")
feature_names = joblib.load("ml/artifacts/risk_scoring/feature_names.pkl")

# Create 30 test samples: 10 HIGH, 10 MEDIUM, 10 LOW risk
test_samples = []
expected_labels = []

# 10 HIGH RISK samples (poor performance indicators)
for i in range(10):
    sample = {
        'failed_simulations': np.random.randint(8, 15),
        'total_simulations': np.random.randint(10, 20),
        'avg_response_time': np.random.uniform(20.0, 30.0),
        'avg_sessions_per_week': np.random.uniform(0.5, 2.0),
        'avg_session_duration': np.random.uniform(5.0, 15.0),
        'login_consistency': np.random.uniform(0.1, 0.4),
        'missed_trainings': np.random.randint(5, 8),
        'feedback_participation_rate': np.random.uniform(0.0, 0.3),
        'days_since_training': np.random.randint(180, 365),
        'click_through_rate': np.random.uniform(0.0, 0.3),
        'no_of_failed_quizzes': np.random.randint(6, 10),
        'no_of_quizzes_passed': np.random.randint(0, 5)
    }
    test_samples.append(sample)
    expected_labels.append('HIGH')

# 10 MEDIUM RISK samples (average performance)
for i in range(10):
    sample = {
        'failed_simulations': np.random.randint(3, 7),
        'total_simulations': np.random.randint(15, 30),
        'avg_response_time': np.random.uniform(10.0, 20.0),
        'avg_sessions_per_week': np.random.uniform(2.0, 5.0),
        'avg_session_duration': np.random.uniform(15.0, 45.0),
        'login_consistency': np.random.uniform(0.4, 0.7),
        'missed_trainings': np.random.randint(2, 4),
        'feedback_participation_rate': np.random.uniform(0.3, 0.7),
        'days_since_training': np.random.randint(60, 180),
        'click_through_rate': np.random.uniform(0.3, 0.7),
        'no_of_failed_quizzes': np.random.randint(2, 5),
        'no_of_quizzes_passed': np.random.randint(5, 12)
    }
    test_samples.append(sample)
    expected_labels.append('MEDIUM')

# 10 LOW RISK samples (good performance indicators)
for i in range(10):
    sample = {
        'failed_simulations': np.random.randint(0, 3),
        'total_simulations': np.random.randint(20, 50),
        'avg_response_time': np.random.uniform(2.0, 10.0),
        'avg_sessions_per_week': np.random.uniform(5.0, 10.0),
        'avg_session_duration': np.random.uniform(45.0, 120.0),
        'login_consistency': np.random.uniform(0.7, 1.0),
        'missed_trainings': np.random.randint(0, 2),
        'feedback_participation_rate': np.random.uniform(0.7, 1.0),
        'days_since_training': np.random.randint(1, 60),
        'click_through_rate': np.random.uniform(0.7, 1.0),
        'no_of_failed_quizzes': np.random.randint(0, 2),
        'no_of_quizzes_passed': np.random.randint(12, 20)
    }
    test_samples.append(sample)
    expected_labels.append('LOW')

# Create DataFrame and ensure feature order matches training
test_df = pd.DataFrame(test_samples)
test_df = test_df[feature_names]

# Make predictions
predictions = model.predict(test_df)
probabilities = model.predict_proba(test_df)

# Calculate accuracy
correct = sum(1 for pred, exp in zip(predictions, expected_labels) if pred == exp)
accuracy = correct / len(predictions)

print("RISK SCORING MODEL VALIDATION")
print("=" * 50)
print(f"Total samples: 30 (10 HIGH, 10 MEDIUM, 10 LOW expected)")
print(f"Model Accuracy: {accuracy:.2f} ({correct}/{len(predictions)} correct)")

print("\nDETAILED RESULTS:")
print("-" * 90)
print(f"{'ID':<3} {'Expected':<8} {'Predicted':<9} {'Correct':<7} {'Confidence':<10} {'Failed Sim':<10} {'Missed Train':<12}")
print("-" * 90)

for i, (pred, exp, prob) in enumerate(zip(predictions, expected_labels, probabilities)):
    max_prob = np.max(prob)
    correct_mark = "✓" if pred == exp else "✗"
    sample = test_samples[i]
    print(f"{i+1:<3} {exp:<8} {pred:<9} {correct_mark:<7} {max_prob:.2f}       {sample['failed_simulations']:<10} {sample['missed_trainings']:<12}")

print("\nCONFUSION MATRIX:")
print("-" * 30)
for exp_risk in ['HIGH', 'MEDIUM', 'LOW']:
    exp_indices = [i for i, exp in enumerate(expected_labels) if exp == exp_risk]
    exp_predictions = [predictions[i] for i in exp_indices]
    high_count = exp_predictions.count('HIGH')
    med_count = exp_predictions.count('MEDIUM')
    low_count = exp_predictions.count('LOW')
    print(f"Expected {exp_risk}: H={high_count}, M={med_count}, L={low_count}")