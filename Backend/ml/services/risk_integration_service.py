"""
Risk Integration Service
========================

Service layer to integrate ML risk scoring with middleware and real-time monitoring.
Provides unified risk assessment combining behavioral patterns and ML predictions.
"""

import logging
from typing import Dict, Optional, List
from datetime import datetime, timedelta
from database.models.users import users as user_repo
from database.models.risk_scores import risk_scores as risk_repo
from ..models.risk_scoring import risk_scoring_ensemble
from ..data.collectors import MLDataCollector
import uuid

logger = logging.getLogger(__name__)

class RiskIntegrationService:
    """
    Unified risk assessment service combining multiple risk factors:
    - ML-based behavioral risk scoring
    - Real-time request pattern analysis
    - Historical risk trends
    - Simulation performance data
    """
    
    def __init__(self):
        self.ml_weight = 0.6  # ML prediction weight
        self.behavioral_weight = 0.3  # Real-time behavior weight
        self.historical_weight = 0.1  # Historical trend weight
        self.data_collector = MLDataCollector()
    
    def assess_comprehensive_risk(self, user_id: str, request_context: Dict = None) -> Dict:
        """
        Comprehensive risk assessment combining ML and behavioral analysis
        
        Args:
            user_id: User identifier
            request_context: Current request context from middleware
            
        Returns:
            Dict with comprehensive risk assessment
        """
        try:
            # Get user data
            user = user_repo.get_user_by_userID(user_id)
            if not user:
                return self._default_risk_response(user_id, "User not found")
            
            # 1. ML-based risk prediction
            ml_risk = self._get_ml_risk_score(user_id)
            
            # 2. Real-time behavioral risk
            behavioral_risk = self._assess_behavioral_risk(user_id, request_context)
            
            # 3. Historical risk trend
            historical_risk = self._get_historical_risk_trend(user_id)
            
            # 4. Combine risk scores
            combined_score = (
                ml_risk['score'] * self.ml_weight +
                behavioral_risk['score'] * self.behavioral_weight +
                historical_risk['score'] * self.historical_weight
            )
            
            # Determine final risk level
            if combined_score >= 0.7:
                risk_level = "HIGH"
            elif combined_score >= 0.4:
                risk_level = "MEDIUM"
            else:
                risk_level = "LOW"
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                ml_risk, behavioral_risk, historical_risk, risk_level
            )
            
            # Store comprehensive risk assessment
            risk_id = self._store_risk_assessment(
                user_id, combined_score, risk_level, user.get('department', 'Unknown')
            )
            
            return {
                "success": True,
                "riskID": risk_id,
                "userID": user_id,
                "overall_risk": {
                    "score": round(combined_score, 3),
                    "level": risk_level,
                    "confidence": self._calculate_confidence(ml_risk, behavioral_risk, historical_risk)
                },
                "risk_breakdown": {
                    "ml_prediction": ml_risk,
                    "behavioral_analysis": behavioral_risk,
                    "historical_trend": historical_risk
                },
                "recommendations": recommendations,
                "assessment_timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in comprehensive risk assessment for user {user_id}: {e}")
            return self._default_risk_response(user_id, str(e))
    
    def _get_ml_risk_score(self, user_id: str) -> Dict:
        """Get ML-based risk prediction"""
        try:
            if not risk_scoring_ensemble.is_trained:
                # Try to load pre-trained models
                if not risk_scoring_ensemble.load_models():
                    return {"score": 0.5, "confidence": 0.0, "source": "ML (untrained)"}
            
            # Collect user behavior data
            user_behavior_data = self.data_collector.collect_user_data(user_id)
            
            # Get ML prediction
            prediction = risk_scoring_ensemble.predict_risk(user_behavior_data)
            
            return {
                "score": prediction['risk_score'],
                "level": prediction['risk_level'],
                "confidence": prediction['confidence'],
                "source": "ML Ensemble",
                "feature_contributions": prediction.get('feature_contributions', {})
            }
            
        except Exception as e:
            logger.warning(f"ML risk scoring failed for user {user_id}: {e}")
            return {"score": 0.5, "confidence": 0.0, "source": "ML (error)", "error": str(e)}
    
    def _assess_behavioral_risk(self, user_id: str, request_context: Dict = None) -> Dict:
        """Assess real-time behavioral risk patterns"""
        try:
            risk_score = 0.0
            risk_factors = []
            
            if request_context:
                # Analyze request patterns
                method = request_context.get('method', 'GET')
                path = request_context.get('path', '')
                user_agent = request_context.get('user_agent', '')
                ip_address = request_context.get('ip_address', '')
                
                # Suspicious method usage
                if method in ['DELETE', 'PUT', 'PATCH']:
                    risk_score += 0.2
                    risk_factors.append(f"Sensitive HTTP method: {method}")
                
                # Admin endpoint access attempts
                if '/admin/' in path or '/api/admin/' in path:
                    risk_score += 0.3
                    risk_factors.append("Admin endpoint access")
                
                # Unusual user agent patterns
                if 'bot' in user_agent.lower() or 'crawler' in user_agent.lower():
                    risk_score += 0.15
                    risk_factors.append("Automated client detected")
            
            # Check recent login patterns
            user = user_repo.get_user_by_userID(user_id)
            if user and user.get('lastLogin'):
                last_login = user['lastLogin']
                if isinstance(last_login, datetime):
                    hours_since_login = (datetime.utcnow() - last_login).total_seconds() / 3600
                    if hours_since_login > 168:  # More than a week
                        risk_score += 0.1
                        risk_factors.append("Infrequent login pattern")
            
            return {
                "score": min(risk_score, 1.0),
                "factors": risk_factors,
                "source": "Behavioral Analysis"
            }
            
        except Exception as e:
            logger.warning(f"Behavioral risk assessment failed for user {user_id}: {e}")
            return {"score": 0.0, "factors": [], "source": "Behavioral (error)", "error": str(e)}
    
    def _get_historical_risk_trend(self, user_id: str) -> Dict:
        """Analyze historical risk trends"""
        try:
            # Get recent risk scores (last 30 days)
            recent_risks = risk_repo.get_risks_by_user(user_id)
            
            if not recent_risks:
                return {"score": 0.5, "trend": "no_data", "source": "Historical"}
            
            # Filter recent assessments (last 30 days)
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            recent_assessments = [
                risk for risk in recent_risks 
                if risk.get('updateTime') and risk['updateTime'] > thirty_days_ago
            ]
            
            if not recent_assessments:
                return {"score": 0.5, "trend": "no_recent_data", "source": "Historical"}
            
            # Calculate trend
            scores = [risk['score'] / 100.0 for risk in recent_assessments]  # Normalize to 0-1
            avg_score = sum(scores) / len(scores)
            
            # Determine trend direction
            if len(scores) >= 2:
                recent_avg = sum(scores[-3:]) / min(3, len(scores))
                older_avg = sum(scores[:-3]) / max(1, len(scores) - 3) if len(scores) > 3 else avg_score
                
                if recent_avg > older_avg + 0.1:
                    trend = "increasing"
                elif recent_avg < older_avg - 0.1:
                    trend = "decreasing"
                else:
                    trend = "stable"
            else:
                trend = "insufficient_data"
            
            return {
                "score": avg_score,
                "trend": trend,
                "assessment_count": len(recent_assessments),
                "source": "Historical Analysis"
            }
            
        except Exception as e:
            logger.warning(f"Historical risk analysis failed for user {user_id}: {e}")
            return {"score": 0.5, "trend": "error", "source": "Historical (error)", "error": str(e)}
    
    def _calculate_confidence(self, ml_risk: Dict, behavioral_risk: Dict, historical_risk: Dict) -> float:
        """Calculate overall confidence in risk assessment"""
        try:
            confidence_factors = []
            
            # ML confidence
            if ml_risk.get('confidence') is not None:
                confidence_factors.append(ml_risk['confidence'])
            
            # Behavioral confidence (based on available data)
            behavioral_confidence = 0.8 if behavioral_risk.get('factors') else 0.3
            confidence_factors.append(behavioral_confidence)
            
            # Historical confidence (based on data availability)
            historical_confidence = min(0.9, historical_risk.get('assessment_count', 0) / 10.0)
            confidence_factors.append(historical_confidence)
            
            return sum(confidence_factors) / len(confidence_factors) if confidence_factors else 0.5
            
        except Exception:
            return 0.5
    
    def _generate_recommendations(self, ml_risk: Dict, behavioral_risk: Dict, 
                                historical_risk: Dict, risk_level: str) -> List[str]:
        """Generate actionable recommendations based on risk assessment"""
        recommendations = []
        
        # ML-based recommendations
        if ml_risk.get('score', 0) > 0.6:
            recommendations.append("Review user simulation performance and training completion")
            recommendations.append("Consider additional security awareness training")
        
        # Behavioral recommendations
        behavioral_factors = behavioral_risk.get('factors', [])
        if any('admin' in factor.lower() for factor in behavioral_factors):
            recommendations.append("Review user access permissions and role assignments")
        
        if any('method' in factor.lower() for factor in behavioral_factors):
            recommendations.append("Monitor user's API usage patterns")
        
        # Historical trend recommendations
        trend = historical_risk.get('trend', '')
        if trend == 'increasing':
            recommendations.append("Investigate recent changes in user behavior")
            recommendations.append("Consider immediate security assessment")
        
        # General recommendations by risk level
        if risk_level == "HIGH":
            recommendations.extend([
                "Immediate security review required",
                "Consider temporary access restrictions",
                "Schedule mandatory security training"
            ])
        elif risk_level == "MEDIUM":
            recommendations.extend([
                "Schedule security awareness session",
                "Monitor user activity closely"
            ])
        
        # Remove duplicates while preserving order
        return list(dict.fromkeys(recommendations))
    
    def _store_risk_assessment(self, user_id: str, score: float, level: str, department: str) -> str:
        """Store comprehensive risk assessment in database"""
        try:
            risk_id = f"RISK-COMP-{uuid.uuid4().hex[:8].upper()}"
            
            risk_repo.create_risk_score(
                riskID=risk_id,
                userID=user_id,
                simulationID="COMPREHENSIVE-ASSESSMENT",
                department=department,
                score=score * 100,  # Convert to 0-100 scale
                riskLevel=level,
                flagged=level == "HIGH"
            )
            
            return risk_id
            
        except Exception as e:
            logger.error(f"Failed to store risk assessment for user {user_id}: {e}")
            return f"RISK-ERROR-{uuid.uuid4().hex[:8].upper()}"
    
    def _default_risk_response(self, user_id: str, error_message: str) -> Dict:
        """Default risk response for error cases"""
        return {
            "success": False,
            "userID": user_id,
            "overall_risk": {
                "score": 0.5,
                "level": "MEDIUM",
                "confidence": 0.0
            },
            "error": error_message,
            "assessment_timestamp": datetime.utcnow().isoformat()
        }

# Global service instance
risk_integration_service = RiskIntegrationService()