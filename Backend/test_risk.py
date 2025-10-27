import joblib
import pandas as pd

# Load trained models and artifacts
logistic = joblib.load("ml/artifacts/risk_scoring/logistic_model.pkl")
xgboost = joblib.load("ml/artifacts/risk_scoring/xgboost_model.pkl")
lightgbm = joblib.load("ml/artifacts/risk_scoring/lightgbm_model.pkl")
scaler = joblib.load("ml/artifacts/risk_scoring/scaler.pkl")
weights = joblib.load("ml/artifacts/risk_scoring/weights.pkl")
feature_names = joblib.load("ml/artifacts/risk_scoring/feature_names.pkl")

models = {"logistic": logistic, "xgboost": xgboost, "lightgbm": lightgbm}

# Fully hand-crafted employee dataset with expected risk levels
employees = [
    # Original 4
    {"failed_simulations": 0, "total_simulations": 5, "avg_response_time": 20,
     "avg_sessions_per_week": 2, "avg_session_duration": 15, "login_consistency": 0.9,
     "missed_trainings": 0, "feedback_participation_rate": 0.9, "days_since_training": 5,
     "click_through_rate": 0.01, "no_of_failed_quizzes": 0, "no_of_quizzes_passed": 2,
     "expected": "LOW"},
    {"failed_simulations": 2, "total_simulations": 5, "avg_response_time": 40,
     "avg_sessions_per_week": 3, "avg_session_duration": 20, "login_consistency": 0.7,
     "missed_trainings": 1, "feedback_participation_rate": 0.5, "days_since_training": 15,
     "click_through_rate": 0.05, "no_of_failed_quizzes": 1, "no_of_quizzes_passed": 1,
     "expected": "MEDIUM"},
    {"failed_simulations": 4, "total_simulations": 5, "avg_response_time": 60,
     "avg_sessions_per_week": 1, "avg_session_duration": 10, "login_consistency": 0.3,
     "missed_trainings": 3, "feedback_participation_rate": 0.2, "days_since_training": 60,
     "click_through_rate": 0.2, "no_of_failed_quizzes": 3, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},
    {"failed_simulations": 5, "total_simulations": 5, "avg_response_time": 70,
     "avg_sessions_per_week": 0, "avg_session_duration": 5, "login_consistency": 0.1,
     "missed_trainings": 5, "feedback_participation_rate": 0.0, "days_since_training": 90,
     "click_through_rate": 0.3, "no_of_failed_quizzes": 5, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},

    # Additional 20 deterministic employees
    {"failed_simulations": 1, "total_simulations": 5, "avg_response_time": 25,
     "avg_sessions_per_week": 2, "avg_session_duration": 18, "login_consistency": 0.85,
     "missed_trainings": 0, "feedback_participation_rate": 0.8, "days_since_training": 10,
     "click_through_rate": 0.02, "no_of_failed_quizzes": 0, "no_of_quizzes_passed": 2,
     "expected": "LOW"},
    {"failed_simulations": 0, "total_simulations": 6, "avg_response_time": 15,
     "avg_sessions_per_week": 3, "avg_session_duration": 20, "login_consistency": 0.95,
     "missed_trainings": 0, "feedback_participation_rate": 0.9, "days_since_training": 3,
     "click_through_rate": 0.01, "no_of_failed_quizzes": 0, "no_of_quizzes_passed": 3,
     "expected": "LOW"},
    {"failed_simulations": 1, "total_simulations": 6, "avg_response_time": 35,
     "avg_sessions_per_week": 2, "avg_session_duration": 25, "login_consistency": 0.8,
     "missed_trainings": 1, "feedback_participation_rate": 0.7, "days_since_training": 12,
     "click_through_rate": 0.03, "no_of_failed_quizzes": 1, "no_of_quizzes_passed": 2,
     "expected": "MEDIUM"},
    {"failed_simulations": 2, "total_simulations": 5, "avg_response_time": 45,
     "avg_sessions_per_week": 3, "avg_session_duration": 15, "login_consistency": 0.65,
     "missed_trainings": 2, "feedback_participation_rate": 0.5, "days_since_training": 20,
     "click_through_rate": 0.05, "no_of_failed_quizzes": 2, "no_of_quizzes_passed": 1,
     "expected": "MEDIUM"},
    {"failed_simulations": 3, "total_simulations": 5, "avg_response_time": 50,
     "avg_sessions_per_week": 1, "avg_session_duration": 12, "login_consistency": 0.4,
     "missed_trainings": 3, "feedback_participation_rate": 0.3, "days_since_training": 40,
     "click_through_rate": 0.1, "no_of_failed_quizzes": 3, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},
    {"failed_simulations": 4, "total_simulations": 6, "avg_response_time": 55,
     "avg_sessions_per_week": 1, "avg_session_duration": 8, "login_consistency": 0.3,
     "missed_trainings": 4, "feedback_participation_rate": 0.2, "days_since_training": 50,
     "click_through_rate": 0.15, "no_of_failed_quizzes": 4, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},
    {"failed_simulations": 2, "total_simulations": 5, "avg_response_time": 38,
     "avg_sessions_per_week": 2, "avg_session_duration": 20, "login_consistency": 0.6,
     "missed_trainings": 2, "feedback_participation_rate": 0.6, "days_since_training": 25,
     "click_through_rate": 0.05, "no_of_failed_quizzes": 2, "no_of_quizzes_passed": 1,
     "expected": "MEDIUM"},
    {"failed_simulations": 1, "total_simulations": 5, "avg_response_time": 28,
     "avg_sessions_per_week": 3, "avg_session_duration": 22, "login_consistency": 0.75,
     "missed_trainings": 1, "feedback_participation_rate": 0.8, "days_since_training": 15,
     "click_through_rate": 0.03, "no_of_failed_quizzes": 1, "no_of_quizzes_passed": 2,
     "expected": "MEDIUM"},
    {"failed_simulations": 0, "total_simulations": 5, "avg_response_time": 18,
     "avg_sessions_per_week": 2, "avg_session_duration": 18, "login_consistency": 0.9,
     "missed_trainings": 0, "feedback_participation_rate": 0.85, "days_since_training": 5,
     "click_through_rate": 0.01, "no_of_failed_quizzes": 0, "no_of_quizzes_passed": 2,
     "expected": "LOW"},
    {"failed_simulations": 3, "total_simulations": 5, "avg_response_time": 50,
     "avg_sessions_per_week": 1, "avg_session_duration": 10, "login_consistency": 0.35,
     "missed_trainings": 3, "feedback_participation_rate": 0.3, "days_since_training": 45,
     "click_through_rate": 0.12, "no_of_failed_quizzes": 3, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},
    {"failed_simulations": 2, "total_simulations": 5, "avg_response_time": 40,
     "avg_sessions_per_week": 2, "avg_session_duration": 18, "login_consistency": 0.5,
     "missed_trainings": 2, "feedback_participation_rate": 0.5, "days_since_training": 30,
     "click_through_rate": 0.05, "no_of_failed_quizzes": 2, "no_of_quizzes_passed": 1,
     "expected": "MEDIUM"},
    {"failed_simulations": 4, "total_simulations": 5, "avg_response_time": 60,
     "avg_sessions_per_week": 1, "avg_session_duration": 8, "login_consistency": 0.25,
     "missed_trainings": 4, "feedback_participation_rate": 0.1, "days_since_training": 55,
     "click_through_rate": 0.18, "no_of_failed_quizzes": 4, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},
    {"failed_simulations": 1, "total_simulations": 6, "avg_response_time": 30,
     "avg_sessions_per_week": 3, "avg_session_duration": 20, "login_consistency": 0.8,
     "missed_trainings": 1, "feedback_participation_rate": 0.7, "days_since_training": 12,
     "click_through_rate": 0.02, "no_of_failed_quizzes": 1, "no_of_quizzes_passed": 2,
     "expected": "MEDIUM"},
    {"failed_simulations": 0, "total_simulations": 5, "avg_response_time": 15,
     "avg_sessions_per_week": 3, "avg_session_duration": 22, "login_consistency": 0.95,
     "missed_trainings": 0, "feedback_participation_rate": 0.9, "days_since_training": 3,
     "click_through_rate": 0.01, "no_of_failed_quizzes": 0, "no_of_quizzes_passed": 3,
     "expected": "LOW"},
    # Continuation of hand-crafted employees (previous 16 already defined)
    {"failed_simulations": 2, "total_simulations": 5, "avg_response_time": 45,
     "avg_sessions_per_week": 2, "avg_session_duration": 15, "login_consistency": 0.6,
     "missed_trainings": 2, "feedback_participation_rate": 0.5, "days_since_training": 25,
     "click_through_rate": 0.05, "no_of_failed_quizzes": 2, "no_of_quizzes_passed": 1,
     "expected": "MEDIUM"},
    {"failed_simulations": 3, "total_simulations": 5, "avg_response_time": 50,
     "avg_sessions_per_week": 1, "avg_session_duration": 10, "login_consistency": 0.35,
     "missed_trainings": 3, "feedback_participation_rate": 0.3, "days_since_training": 45,
     "click_through_rate": 0.12, "no_of_failed_quizzes": 3, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},
    {"failed_simulations": 1, "total_simulations": 6, "avg_response_time": 30,
     "avg_sessions_per_week": 3, "avg_session_duration": 22, "login_consistency": 0.8,
     "missed_trainings": 1, "feedback_participation_rate": 0.7, "days_since_training": 12,
     "click_through_rate": 0.02, "no_of_failed_quizzes": 1, "no_of_quizzes_passed": 2,
     "expected": "MEDIUM"},
    {"failed_simulations": 0, "total_simulations": 5, "avg_response_time": 18,
     "avg_sessions_per_week": 2, "avg_session_duration": 18, "login_consistency": 0.9,
     "missed_trainings": 0, "feedback_participation_rate": 0.85, "days_since_training": 5,
     "click_through_rate": 0.01, "no_of_failed_quizzes": 0, "no_of_quizzes_passed": 2,
     "expected": "LOW"},
    {"failed_simulations": 4, "total_simulations": 5, "avg_response_time": 65,
     "avg_sessions_per_week": 0, "avg_session_duration": 5, "login_consistency": 0.2,
     "missed_trainings": 5, "feedback_participation_rate": 0.1, "days_since_training": 70,
     "click_through_rate": 0.25, "no_of_failed_quizzes": 5, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},
    {"failed_simulations": 3, "total_simulations": 6, "avg_response_time": 55,
     "avg_sessions_per_week": 1, "avg_session_duration": 10, "login_consistency": 0.3,
     "missed_trainings": 3, "feedback_participation_rate": 0.2, "days_since_training": 50,
     "click_through_rate": 0.15, "no_of_failed_quizzes": 3, "no_of_quizzes_passed": 1,
     "expected": "HIGH"},
    {"failed_simulations": 1, "total_simulations": 5, "avg_response_time": 25,
     "avg_sessions_per_week": 2, "avg_session_duration": 20, "login_consistency": 0.75,
     "missed_trainings": 1, "feedback_participation_rate": 0.7, "days_since_training": 10,
     "click_through_rate": 0.02, "no_of_failed_quizzes": 1, "no_of_quizzes_passed": 2,
     "expected": "MEDIUM"},
    {"failed_simulations": 2, "total_simulations": 5, "avg_response_time": 42,
     "avg_sessions_per_week": 2, "avg_session_duration": 15, "login_consistency": 0.55,
     "missed_trainings": 2, "feedback_participation_rate": 0.5, "days_since_training": 20,
     "click_through_rate": 0.05, "no_of_failed_quizzes": 2, "no_of_quizzes_passed": 1,
     "expected": "MEDIUM"},
    {"failed_simulations": 0, "total_simulations": 6, "avg_response_time": 18,
     "avg_sessions_per_week": 3, "avg_session_duration": 22, "login_consistency": 0.95,
     "missed_trainings": 0, "feedback_participation_rate": 0.9, "days_since_training": 3,
     "click_through_rate": 0.01, "no_of_failed_quizzes": 0, "no_of_quizzes_passed": 3,
     "expected": "LOW"},
    {"failed_simulations": 5, "total_simulations": 5, "avg_response_time": 70,
     "avg_sessions_per_week": 0, "avg_session_duration": 5, "login_consistency": 0.1,
     "missed_trainings": 5, "feedback_participation_rate": 0.0, "days_since_training": 80,
     "click_through_rate": 0.3, "no_of_failed_quizzes": 5, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},
    {"failed_simulations": 2, "total_simulations": 5, "avg_response_time": 38,
     "avg_sessions_per_week": 2, "avg_session_duration": 18, "login_consistency": 0.6,
     "missed_trainings": 1, "feedback_participation_rate": 0.6, "days_since_training": 15,
     "click_through_rate": 0.05, "no_of_failed_quizzes": 2, "no_of_quizzes_passed": 1,
     "expected": "MEDIUM"},
    {"failed_simulations": 1, "total_simulations": 6, "avg_response_time": 20,
     "avg_sessions_per_week": 3, "avg_session_duration": 20, "login_consistency": 0.85,
     "missed_trainings": 0, "feedback_participation_rate": 0.8, "days_since_training": 7,
     "click_through_rate": 0.01, "no_of_failed_quizzes": 0, "no_of_quizzes_passed": 3,
     "expected": "LOW"},
    {"failed_simulations": 3, "total_simulations": 5, "avg_response_time": 55,
     "avg_sessions_per_week": 1, "avg_session_duration": 10, "login_consistency": 0.3,
     "missed_trainings": 3, "feedback_participation_rate": 0.25, "days_since_training": 45,
     "click_through_rate": 0.1, "no_of_failed_quizzes": 3, "no_of_quizzes_passed": 0,
     "expected": "HIGH"},
]

# Convert to DataFrame
df = pd.DataFrame(employees)
X_scaled = scaler.transform(df[feature_names])

# Predict using ensemble
correct = 0
total = len(df)

print("\nEmployee Risk Predictions Test:\n")
for idx, row in df.iterrows():
    preds = {name: model.predict_proba([X_scaled[idx]])[0][1] for name, model in models.items()}
    ensemble_score = sum(preds[name] * weights[name] for name in preds)

    # Determine risk level
    if ensemble_score >= 0.7:
        risk_level = "HIGH"
    elif ensemble_score >= 0.4:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    expected = row["expected"]
    is_correct = risk_level == expected
    if is_correct:
        correct += 1

    status = "✅" if is_correct else "❌"
    print(f"Employee {idx+1}: Predicted={risk_level}, Expected={expected}, Score={ensemble_score:.3f} {status}")

accuracy = correct / total * 100
print(f"\nOverall test accuracy: {accuracy:.1f}%")