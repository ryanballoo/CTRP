#!/usr/bin/env python3
"""
Risk Scoring Test Script
========================
Test the risk scoring system with sample user data
"""

import sys
import os

# Add the Backend directory to Python path
backend_path = os.path.join(os.path.dirname(__file__), 'Backend')
sys.path.insert(0, backend_path)

from ml.models.risk_scoring import RiskScoringEnsemble
import numpy as np

def create_sample_training_data():
    """Generate sample training data for testing"""
    np.random.seed(42)
    
    training_data = []
    
    # High-risk users (poor performance)
    for i in range(50):
        training_data.append({
            'failed_simulations': np.random.randint(8, 15),
            'total_simulations': np.random.randint(10, 20),
            'avg_response_time': np.random.uniform(45, 90),
            'total_sessions': np.random.randint(5, 15),
            'avg_sessions_per_week': np.random.uniform(0.5, 2.0),
            'avg_session_duration': np.random.uniform(5, 15),
            'login_consistency': np.random.uniform(0.1, 0.4),
            'missed_trainings': np.random.randint(3, 8),
            'feedback_participation_rate': np.random.uniform(0.0, 0.3),
            'days_since_training': np.random.randint(60, 200),
            'department_risk_avg': np.random.uniform(0.6, 0.9),
            'click_through_rate': np.random.uniform(0.0, 0.2),
            'no_of_failed_quizzes': np.random.randint(5, 12),
            'no_of_quizzes_passed': np.random.randint(0, 5),
            'is_high_risk': 1
        })
    
    # Low-risk users (good performance)
    for i in range(50):
        training_data.append({
            'failed_simulations': np.random.randint(0, 3),
            'total_simulations': np.random.randint(15, 25),
            'avg_response_time': np.random.uniform(10, 30),
            'total_sessions': np.random.randint(20, 40),
            'avg_sessions_per_week': np.random.uniform(3.0, 7.0),
            'avg_session_duration': np.random.uniform(20, 45),
            'login_consistency': np.random.uniform(0.7, 1.0),
            'missed_trainings': np.random.randint(0, 2),
            'feedback_participation_rate': np.random.uniform(0.7, 1.0),
            'days_since_training': np.random.randint(1, 30),
            'department_risk_avg': np.random.uniform(0.1, 0.4),
            'click_through_rate': np.random.uniform(0.6, 1.0),
            'no_of_failed_quizzes': np.random.randint(0, 2),
            'no_of_quizzes_passed': np.random.randint(8, 15),
            'is_high_risk': 0
        })
    
    return training_data

def create_test_users():
    """Create sample users for risk scoring"""
    return [
        {
            'name': 'High Risk User',
            'failed_simulations': 12,
            'total_simulations': 15,
            'avg_response_time': 75,
            'total_sessions': 8,
            'avg_sessions_per_week': 1.2,
            'avg_session_duration': 8,
            'login_consistency': 0.2,
            'missed_trainings': 6,
            'feedback_participation_rate': 0.1,
            'days_since_training': 120,
            'department_risk_avg': 0.8,
            'click_through_rate': 0.1,
            'no_of_failed_quizzes': 8,
            'no_of_quizzes_passed': 2
        },
        {
            'name': 'Medium Risk User',
            'failed_simulations': 5,
            'total_simulations': 12,
            'avg_response_time': 35,
            'total_sessions': 18,
            'avg_sessions_per_week': 2.5,
            'avg_session_duration': 18,
            'login_consistency': 0.6,
            'missed_trainings': 2,
            'feedback_participation_rate': 0.5,
            'days_since_training': 45,
            'department_risk_avg': 0.5,
            'click_through_rate': 0.4,
            'no_of_failed_quizzes': 3,
            'no_of_quizzes_passed': 7
        },
        {
            'name': 'Low Risk User',
            'failed_simulations': 1,
            'total_simulations': 20,
            'avg_response_time': 15,
            'total_sessions': 35,
            'avg_sessions_per_week': 5.0,
            'avg_session_duration': 30,
            'login_consistency': 0.9,
            'missed_trainings': 0,
            'feedback_participation_rate': 0.9,
            'days_since_training': 10,
            'department_risk_avg': 0.2,
            'click_through_rate': 0.8,
            'no_of_failed_quizzes': 0,
            'no_of_quizzes_passed': 12
        }
    ]

def test_risk_scoring():
    """Test the risk scoring system"""
    print("🔍 Testing CyberNest Risk Scoring System")
    print("=" * 50)
    
    # Initialize the ensemble
    ensemble = RiskScoringEnsemble()
    
    # Create training data
    print("📊 Generating training data...")
    training_data = create_sample_training_data()
    print(f"✅ Created {len(training_data)} training samples")
    
    # Train the models
    print("\n🤖 Training risk scoring models...")
    try:
        results = ensemble.train(training_data)
        print("✅ Training completed successfully!")
        
        for model_name, metrics in results.items():
            print(f"   {model_name}: AUC = {metrics['cv_auc_mean']:.3f} ± {metrics['cv_auc_std']:.3f}")
    
    except Exception as e:
        print(f"❌ Training failed: {e}")
        return
    
    # Test with sample users
    print("\n👥 Testing with sample users...")
    test_users = create_test_users()
    
    for user in test_users:
        print(f"\n📋 User: {user['name']}")
        print("-" * 30)
        
        # Calculate risk score
        risk_result = ensemble.predict_risk(user)
        
        print(f"Risk Score: {risk_result['risk_score']}")
        print(f"Risk Level: {risk_result['risk_level']}")
        print(f"Confidence: {risk_result['confidence']}")
        
        # Show model predictions
        print("Model Predictions:")
        for model, pred in risk_result['model_predictions'].items():
            print(f"  {model}: {pred:.3f}")
        
        # Show top risk factors
        if risk_result['feature_contributions']:
            top_features = sorted(
                risk_result['feature_contributions'].items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:5]
            
            print("Top Risk Factors:")
            for feature, importance in top_features:
                print(f"  {feature}: {importance:.3f}")

if __name__ == "__main__":
    test_risk_scoring()