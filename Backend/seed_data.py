#!/usr/bin/env python
"""
Seed ML training features for employees in ORG-04A0BA22DD with risk-aware realism.

✅ Generates features consistent with LOW / MEDIUM / HIGH risk profiles.
✅ Computes deterministic risk_score [0..1] and risk_level from features.
✅ Adds soft probability placeholders (prob_low, prob_medium, prob_high).
✅ Updates MongoDB with all features and metadata.
✅ Tests risk lifecycle archiving and updating system.

Designed for better machine learning training consistency and realism.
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
user_analytics_collection = db["user_analytics"]
training_metrics_collection = db["training_metrics"]

# ---- Config ----
target_org = "ORG-542ABC3460"  # ctrp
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


# ---- Core Helpers ----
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
    # Convert to 0-100 scale for comparison
    score_100 = score * 100
    if score_100 >= 70:
        return "HIGH"
    elif score_100 >= 40:
        return "MEDIUM"
    else:
        return "LOW"


def compute_probabilities(score):
    """Estimate soft probabilities for multi-class"""
    prob_high = max(0.0, (score - 0.4) / 0.6)
    prob_low = max(0.0, (0.4 - score) / 0.4)
    prob_medium = 1.0 - prob_high - prob_low
    prob_medium = max(0.0, min(1.0, prob_medium))
    return round(prob_low, 3), round(prob_medium, 3), round(prob_high, 3)


# ---- Risk-based Feature Generator ----
def generate_features_for_risk(risk_tier):
    ranges = {
        "LOW": {
            "failed_simulations": (0, 2),
            "missed_trainings": (0, 1),
            "login_consistency": (0.8, 1.0),
            "no_of_failed_quizzes": (0, 1),
            "no_of_quizzes_passed": (7, 10),
            "avg_response_time": (5, 30),
            "days_since_training": (0, 90),
            "click_through_rate": (0.0, 0.2),
            "feedback_participation_rate": (0.7, 1.0),
            "avg_session_duration": (60, 120),
            "avg_sessions_per_week": (5, 10),
            "total_sessions": (30, 50),
        },
        "MEDIUM": {
            "failed_simulations": (3, 6),
            "missed_trainings": (2, 3),
            "login_consistency": (0.5, 0.8),
            "no_of_failed_quizzes": (2, 3),
            "no_of_quizzes_passed": (4, 7),
            "avg_response_time": (30, 70),
            "days_since_training": (90, 200),
            "click_through_rate": (0.2, 0.4),
            "feedback_participation_rate": (0.4, 0.7),
            "avg_session_duration": (30, 60),
            "avg_sessions_per_week": (2, 5),
            "total_sessions": (15, 30),
        },
        "HIGH": {
            "failed_simulations": (7, 10),
            "missed_trainings": (4, 5),
            "login_consistency": (0.1, 0.5),
            "no_of_failed_quizzes": (4, 5),
            "no_of_quizzes_passed": (0, 3),
            "avg_response_time": (70, 120),
            "days_since_training": (200, 365),
            "click_through_rate": (0.4, 0.5),
            "feedback_participation_rate": (0.0, 0.4),
            "avg_session_duration": (5, 30),
            "avg_sessions_per_week": (0.5, 2),
            "total_sessions": (5, 15),
        }
    }

    r = ranges[risk_tier]
    return {
        "failed_simulations": random.randint(*r["failed_simulations"]),
        "total_simulations": random.randint(5, 20),
        "avg_response_time": round(random.uniform(*r["avg_response_time"]), 2),
        "total_sessions": random.randint(*r["total_sessions"]),
        "avg_sessions_per_week": round(random.uniform(*r["avg_sessions_per_week"]), 2),
        "avg_session_duration": round(random.uniform(*r["avg_session_duration"]), 2),
        "login_consistency": round(random.uniform(*r["login_consistency"]), 2),
        "missed_trainings": random.randint(*r["missed_trainings"]),
        "feedback_participation_rate": round(random.uniform(*r["feedback_participation_rate"]), 2),
        "days_since_training": random.randint(*r["days_since_training"]),
        "click_through_rate": round(random.uniform(*r["click_through_rate"]), 3),
        "no_of_failed_quizzes": random.randint(*r["no_of_failed_quizzes"]),
        "no_of_quizzes_passed": random.randint(*r["no_of_quizzes_passed"]),
    }


# ---- Main ----
employees = list(collection.find({
    "organizationID": target_org,
    "role": target_role
}))

print(f"Successfully connected to MongoDB Atlas!")
print(f"Found {len(employees)} employees in {target_org}")

for user in employees:
    # Weighted risk distribution (more low/medium, fewer high)
    target_risk = random.choices(["LOW", "MEDIUM", "HIGH"], weights=[0.4, 0.4, 0.2])[0]
    features = generate_features_for_risk(target_risk)

    risk_score = compute_risk_score(features)
    risk_level = risk_level_from_score(risk_score)
    prob_low, prob_medium, prob_high = compute_probabilities(risk_score)

    features_update = {
        **features,
        "risk_score": round(risk_score * 100),  # Convert to 0-100 scale as whole number
        "risk_level": risk_level,
    }

    # Archive current risk data before updating (if exists)
    user_id = user.get('userID')
    if user_id and user.get('risk_score') is not None:
        # Archive to risk_scores collection
        from database.models.risk_scores import risk_scores as risk_repo
        archive_id = f"SEED-ARCH-{user_id}-{int(datetime.utcnow().timestamp())}"
        try:
            risk_repo.create_risk_score(
                riskID=archive_id,
                userID=user_id,
                simulationID="SEED_DATA_UPDATE",
                department=user.get('department', 'Unknown'),
                score=user.get('risk_score', 0),
                riskLevel=user.get('risk_level', 'LOW'),
                flagged=user.get('risk_level') == 'HIGH'
            )
        except Exception as e:
            print(f"  Archive failed for {user_id}: {e}")
    
    # Update with new risk data
    collection.update_one({"_id": user["_id"]}, {"$set": features_update})

    # Create user analytics data
    analytics_data = {
        "userID": user_id,
        "organizationID": target_org,
        "total_sessions": features["total_sessions"],
        "avg_sessions_per_week": features["avg_sessions_per_week"],
        "avg_session_duration": features["avg_session_duration"],
        "login_consistency": features["login_consistency"],
        "last_login": datetime.utcnow(),
        "last_quiz_date": datetime.utcnow(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    # Upsert user analytics
    user_analytics_collection.update_one(
        {"userID": user_id},
        {"$set": analytics_data},
        upsert=True
    )

    # Create training metrics data
    training_data = {
        "userID": user_id,
        "organizationID": target_org,
        "missed_trainings": features["missed_trainings"],
        "feedback_participation_rate": features["feedback_participation_rate"],
        "days_since_training": features["days_since_training"],
        "no_of_failed_quizzes": features["no_of_failed_quizzes"],
        "no_of_quizzes_passed": features["no_of_quizzes_passed"],
        "training_completion_rate": round(features["no_of_quizzes_passed"] / max(features["no_of_quizzes_passed"] + features["no_of_failed_quizzes"], 1), 2),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    # Upsert training metrics
    training_metrics_collection.update_one(
        {"userID": user_id},
        {"$set": training_data},
        upsert=True
    )

    print(f"Target: {target_risk}, Computed: {risk_level} "
          f"(Score: {risk_score:.3f}, P=[{prob_low},{prob_medium},{prob_high}]) - {user.get('email','unknown')}")
    print(f"  Analytics: {features['total_sessions']} sessions, {features['avg_sessions_per_week']}/week")
    print(f"  Training: {features['no_of_quizzes_passed']} passed, {features['no_of_failed_quizzes']} failed")

print(f"\n{len(employees)} employees updated with risk-aware features and probabilities.")
print("Old risk data archived to risk_scores collection.")
print("New risk data updated in users collection.")
print("User analytics data populated in user_analytics collection.")
print("Training metrics data populated in training_metrics collection.")
print("Risk lifecycle system demonstrated successfully!")
