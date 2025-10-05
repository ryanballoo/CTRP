#!/usr/bin/env python3
"""
Risk Factor Analysis
===================
Analyze what causes different risk scores
"""

import sys
import os
backend_path = os.path.join(os.path.dirname(__file__), 'Backend')
sys.path.insert(0, backend_path)

from ml.models.risk_scoring import RiskScoringEnsemble
import numpy as np

def analyze_user_risk_factors():
    """Analyze what makes each user's risk score different"""
    
    # Sample users from the test
    users = [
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
    
    print("🔍 Risk Factor Analysis")
    print("=" * 60)
    
    for user in users:
        print(f"\n👤 {user['name']}")
        print("-" * 40)
        
        # Calculate derived metrics
        success_rate = (user['total_simulations'] - user['failed_simulations']) / user['total_simulations']
        quiz_success_rate = user['no_of_quizzes_passed'] / (user['no_of_quizzes_passed'] + user['no_of_failed_quizzes']) if (user['no_of_quizzes_passed'] + user['no_of_failed_quizzes']) > 0 else 0
        
        print(f"📊 Key Risk Indicators:")
        print(f"  Simulation Success Rate: {success_rate:.1%} ({user['total_simulations'] - user['failed_simulations']}/{user['total_simulations']})")
        print(f"  Quiz Success Rate: {quiz_success_rate:.1%} ({user['no_of_quizzes_passed']}/{user['no_of_quizzes_passed'] + user['no_of_failed_quizzes']})")
        print(f"  Response Time: {user['avg_response_time']}s")
        print(f"  Login Consistency: {user['login_consistency']:.1%}")
        print(f"  Missed Trainings: {user['missed_trainings']}")
        print(f"  Days Since Training: {user['days_since_training']}")
        print(f"  Engagement: {user['avg_sessions_per_week']:.1f} sessions/week")
        print(f"  Feedback Participation: {user['feedback_participation_rate']:.1%}")
        
        # Risk factors (higher = more risk)
        risk_factors = []
        
        if success_rate < 0.5:
            risk_factors.append(f"❌ Poor simulation performance ({success_rate:.1%})")
        elif success_rate < 0.8:
            risk_factors.append(f"⚠️ Moderate simulation performance ({success_rate:.1%})")
        else:
            risk_factors.append(f"✅ Good simulation performance ({success_rate:.1%})")
            
        if quiz_success_rate < 0.5:
            risk_factors.append(f"❌ Poor quiz performance ({quiz_success_rate:.1%})")
        elif quiz_success_rate < 0.8:
            risk_factors.append(f"⚠️ Moderate quiz performance ({quiz_success_rate:.1%})")
        else:
            risk_factors.append(f"✅ Good quiz performance ({quiz_success_rate:.1%})")
            
        if user['avg_response_time'] > 60:
            risk_factors.append(f"❌ Slow response time ({user['avg_response_time']}s)")
        elif user['avg_response_time'] > 30:
            risk_factors.append(f"⚠️ Moderate response time ({user['avg_response_time']}s)")
        else:
            risk_factors.append(f"✅ Fast response time ({user['avg_response_time']}s)")
            
        if user['login_consistency'] < 0.4:
            risk_factors.append(f"❌ Poor login consistency ({user['login_consistency']:.1%})")
        elif user['login_consistency'] < 0.7:
            risk_factors.append(f"⚠️ Moderate login consistency ({user['login_consistency']:.1%})")
        else:
            risk_factors.append(f"✅ Good login consistency ({user['login_consistency']:.1%})")
            
        if user['missed_trainings'] > 3:
            risk_factors.append(f"❌ Many missed trainings ({user['missed_trainings']})")
        elif user['missed_trainings'] > 1:
            risk_factors.append(f"⚠️ Some missed trainings ({user['missed_trainings']})")
        else:
            risk_factors.append(f"✅ Few missed trainings ({user['missed_trainings']})")
            
        if user['days_since_training'] > 90:
            risk_factors.append(f"❌ Long time since training ({user['days_since_training']} days)")
        elif user['days_since_training'] > 30:
            risk_factors.append(f"⚠️ Moderate time since training ({user['days_since_training']} days)")
        else:
            risk_factors.append(f"✅ Recent training ({user['days_since_training']} days)")
        
        print(f"\n🎯 Risk Assessment:")
        for factor in risk_factors:
            print(f"  {factor}")

if __name__ == "__main__":
    analyze_user_risk_factors()