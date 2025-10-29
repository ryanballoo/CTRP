#!/usr/bin/env python
"""
Seed ML training features for employees in ORG-9E12E50C0B for multi-class risk scoring.

- Generates realistic random features
- Computes deterministic risk_score [0..1]
- Derives risk_level (LOW/MEDIUM/HIGH) from score
- Adds probability placeholders for multi-class training
- Updates MongoDB
"""

import importlib.util
import os
import sys
import random
from datetime import datetime

# ---- Load mongoConnection.py ----
mongoPath = os.path.abspath(os.path.join(os.path.dirname(__file__),
                                         "database", "models", "mongoConnection.py"))
spec = importlib.util.spec_from_file_location("mongoConnection", mongoPath)
mongoModule = importlib.util.module_from_spec(spec)
sys.modules["mongoConnection"] = mongoModule
spec.loader.exec_module(mongoModule)
db = mongoModule.db
collection = db["users"]

# ---- Config ----
target_org = "ORG-9E12E50C0B"
target_role = "EMPLOYEE"

CAPS = {
    "failed_simulations": 10.0,
    "missed_trainings": 5.0,
    "no_of_failed_quizzes": 5.0,
    "no_of_quizzes_passed": 10.0,
    "avg_response_time": 120.0,
    "days_since_training": 365.0,
    "click_through_rate": 1.0
}

WEIGHTS = {
    "failed_simulations": 0.28,
    "missed_trainings": 0.20,
    "login_consistency": 0.18,
    "no_of_failed_quizzes": 0.12,
    "no_of_quizzes_passed": 0.08,
    "avg_response_time": 0.05,
    "days_since_training": 0.04,
    "click_through_rate": 0.05
}

def normalize(value, cap):
    try:
        v = float(value)
    except Exception:
        v = 0.0
    v = max(0.0, min(v, cap))
    return v / cap if cap > 0 else 0.0

def compute_risk_score(features):
    """Compute deterministic risk score [0,1]"""
    score = 0.0
    score += WEIGHTS["failed_simulations"] * normalize(features["failed_simulations"], CAPS["failed_simulations"])
    score += WEIGHTS["missed_trainings"] * normalize(features["missed_trainings"], CAPS["missed_trainings"])
    login_consistency = max(0.0, min(1.0, float(features.get("login_consistency", 0.0))))
    score += WEIGHTS["login_consistency"] * (1.0 - login_consistency)
    score += WEIGHTS["no_of_failed_quizzes"] * normalize(features["no_of_failed_quizzes"], CAPS["no_of_failed_quizzes"])
    score += WEIGHTS["no_of_quizzes_passed"] * (1.0 - normalize(features.get("no_of_quizzes_passed", 0), CAPS["no_of_quizzes_passed"]))
    score += WEIGHTS["avg_response_time"] * normalize(features.get("avg_response_time", 0), CAPS["avg_response_time"])
    score += WEIGHTS["days_since_training"] * normalize(features.get("days_since_training", 0), CAPS["days_since_training"])
    score += WEIGHTS["click_through_rate"] * normalize(features.get("click_through_rate", 0.0), CAPS["click_through_rate"])
    return max(0.0, min(1.0, score))

def risk_level_from_score(score):
    """Convert score to LOW/MEDIUM/HIGH"""
    if score >= 0.7:
        return "HIGH"
    elif score >= 0.4:
        return "MEDIUM"
    else:
        return "LOW"

def compute_probabilities(score):
    """Estimate soft probabilities for multi-class (simple linear mapping)"""
    prob_high = max(0.0, (score - 0.4) / 0.6)  # 0.4..1 → 0..1
    prob_low = max(0.0, (0.4 - score) / 0.4)   # 0..0.4 → 1..0
    prob_medium = 1.0 - prob_high - prob_low
    # Clamp
    prob_medium = max(0.0, min(1.0, prob_medium))
    return round(prob_low,3), round(prob_medium,3), round(prob_high,3)

# ---- Find employees ----
employees = list(collection.find({
    "organizationID": target_org,
    "role": target_role
}))

print(f"Found {len(employees)} employees in {target_org}")

# ---- Seed features and labels ----
for user in employees:
    features = {
        "failed_simulations": random.randint(0, 10),
        "total_simulations": random.randint(5, 20),
        "avg_response_time": round(random.uniform(5.0, 90.0), 2),
        "total_sessions": random.randint(5, 50),
        "avg_sessions_per_week": round(random.uniform(0.5, 10.0), 2),
        "avg_session_duration": round(random.uniform(5.0, 120.0), 2),
        "login_consistency": round(random.uniform(0.1, 1.0), 2),
        "missed_trainings": random.randint(0, 5),
        "feedback_participation_rate": round(random.uniform(0.0, 1.0), 2),
        "days_since_training": random.randint(0, 365),
        "click_through_rate": round(random.uniform(0.0, 0.5), 3),
        "no_of_failed_quizzes": random.randint(0, 5),
        "no_of_quizzes_passed": random.randint(0, 10)
    }

    risk_score = compute_risk_score(features)
    risk_level = risk_level_from_score(risk_score)
    prob_low, prob_medium, prob_high = compute_probabilities(risk_score)

    features_update = {
        **features,
        "risk_score": round(risk_score, 3),
        "risk_level": risk_level,
        "prob_low": prob_low,
        "prob_medium": prob_medium,
        "prob_high": prob_high,
        "training_data_generated_at": datetime.utcnow()
    }

    collection.update_one({"_id": user["_id"]}, {"$set": features_update})
    print(f"Updated {user.get('email','unknown')}: risk={risk_level}, score={risk_score:.3f}, probs=({prob_low},{prob_medium},{prob_high})")

print(f"✅ {len(employees)} employees updated with deterministic features, risk levels, and multi-class probabilities.")
