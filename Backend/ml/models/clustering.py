"""
Behavioral Clustering Models
============================

K-Means and DBSCAN clustering for user behavioral analysis
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, calinski_harabasz_score
import joblib
import mlflow
from typing import Dict, List, Tuple, Optional
from ..config.settings import MLSettings

class BehavioralClustering:
    """User behavioral clustering using multiple algorithms"""
    
    def __init__(self):
        self.kmeans_model = None
        self.dbscan_model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = []
        self.optimal_clusters = 3
        # Try to load existing models
        self.load_models()
        
    def extract_behavioral_features(self, user_data: Dict) -> np.ndarray:
        """Extract behavioral features for clustering"""
        features = {
            'avg_response_time': user_data.get('avg_response_time', 0),
            'click_through_rate': user_data.get('click_through_rate', 0),
            'report_phishing_rate': user_data.get('report_phishing_rate', 0),
            'avg_sessions_per_week': user_data.get('avg_sessions_per_week', 0),
            'avg_session_duration': user_data.get('avg_session_duration', 0),
            'missed_trainings_rate': user_data.get('missed_trainings', 0) / max(user_data.get('total_sessions', 1), 1),
            'simulation_success_rate': self._calculate_success_rate(user_data),
            'training_engagement': user_data.get('training_completion_rate', 0),
            'security_awareness_score': user_data.get('security_awareness_score', 0.5),
            'feedback_participation_rate': user_data.get('feedback_participation_rate', 0),
            'quiz_success_rate': user_data.get('no_of_quizzes_passed', 0) / max(user_data.get('no_of_quizzes_passed', 0) + user_data.get('no_of_failed_quizzes', 0), 1)
        }
        
        self.feature_names = list(features.keys())
        return np.array(list(features.values())).reshape(1, -1)
    
    def _calculate_success_rate(self, user_data: Dict) -> float:
        """Calculate simulation success rate"""
        total = user_data.get('total_simulations', 0)
        failed = user_data.get('failed_simulations', 0)
        return (total - failed) / total if total > 0 else 0.5
    
    def find_optimal_clusters(self, X: np.ndarray, max_clusters: int = 10) -> int:
        """Find optimal number of clusters using silhouette score"""
        silhouette_scores = []
        cluster_range = range(2, min(max_clusters + 1, len(X)))
        
        for n_clusters in cluster_range:
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            cluster_labels = kmeans.fit_predict(X)
            silhouette_avg = silhouette_score(X, cluster_labels)
            silhouette_scores.append(silhouette_avg)
        
        optimal_idx = np.argmax(silhouette_scores)
        return cluster_range[optimal_idx]
    
    def train_clustering_models(self, user_data_list: List[Dict]) -> Dict:
        """Train both K-Means and DBSCAN models"""
        
        # Prepare feature matrix
        feature_matrix = []
        for user_data in user_data_list:
            features = self.extract_behavioral_features(user_data)
            feature_matrix.append(features.flatten())
        
        X = np.array(feature_matrix)
        X_scaled = self.scaler.fit_transform(X)
        
        results = {}
        
        with mlflow.start_run(run_name="behavioral_clustering"):
            # Find optimal number of clusters
            self.optimal_clusters = self.find_optimal_clusters(X_scaled)
            mlflow.log_param("optimal_clusters", self.optimal_clusters)
            
            # Train K-Means
            self.kmeans_model = KMeans(
                n_clusters=self.optimal_clusters, 
                random_state=42,
                n_init=10
            )
            kmeans_labels = self.kmeans_model.fit_predict(X_scaled)
            
            # K-Means metrics
            kmeans_silhouette = silhouette_score(X_scaled, kmeans_labels)
            kmeans_calinski = calinski_harabasz_score(X_scaled, kmeans_labels)
            
            mlflow.log_metric("kmeans_silhouette_score", kmeans_silhouette)
            mlflow.log_metric("kmeans_calinski_harabasz", kmeans_calinski)
            
            # Train DBSCAN
            self.dbscan_model = DBSCAN(eps=0.5, min_samples=5)
            dbscan_labels = self.dbscan_model.fit_predict(X_scaled)
            
            # DBSCAN metrics
            n_clusters_dbscan = len(set(dbscan_labels)) - (1 if -1 in dbscan_labels else 0)
            n_noise = list(dbscan_labels).count(-1)
            
            if n_clusters_dbscan > 1:
                dbscan_silhouette = silhouette_score(X_scaled, dbscan_labels)
                mlflow.log_metric("dbscan_silhouette_score", dbscan_silhouette)
            else:
                dbscan_silhouette = 0
            
            mlflow.log_metric("dbscan_n_clusters", n_clusters_dbscan)
            mlflow.log_metric("dbscan_n_noise", n_noise)
            
            # Log models
            mlflow.sklearn.log_model(self.kmeans_model, "kmeans_model")
            mlflow.sklearn.log_model(self.dbscan_model, "dbscan_model")
            
            results = {
                'kmeans': {
                    'n_clusters': self.optimal_clusters,
                    'silhouette_score': kmeans_silhouette,
                    'calinski_harabasz': kmeans_calinski,
                    'labels': kmeans_labels.tolist()
                },
                'dbscan': {
                    'n_clusters': n_clusters_dbscan,
                    'n_noise': n_noise,
                    'silhouette_score': dbscan_silhouette,
                    'labels': dbscan_labels.tolist()
                }
            }
        
        self.is_trained = True
        return results
    
    def predict_cluster(self, user_data: Dict, method: str = 'kmeans') -> Dict:
        """Predict user cluster membership"""
        if not self.is_trained:
            # Fallback clustering based on simple rules
            return self._fallback_cluster_prediction(user_data)
        
        features = self.extract_behavioral_features(user_data)
        features_scaled = self.scaler.transform(features)
        
        if method == 'kmeans' and self.kmeans_model:
            cluster_id = self.kmeans_model.predict(features_scaled)[0]
            # Calculate distance to cluster center for confidence
            distances = self.kmeans_model.transform(features_scaled)[0]
            confidence = 1.0 / (1.0 + distances[cluster_id])  # Inverse distance
            
        elif method == 'dbscan' and self.dbscan_model:
            # DBSCAN doesn't have predict method, use fit_predict on single sample
            cluster_id = self.dbscan_model.fit_predict(features_scaled)[0]
            confidence = 0.8 if cluster_id != -1 else 0.2  # Simple confidence
            
        else:
            return {'cluster_id': -1, 'cluster_name': 'Unknown', 'confidence': 0.0}
        
        cluster_name = self._get_cluster_name(cluster_id)
        
        return {
            'cluster_id': int(cluster_id),
            'cluster_name': cluster_name,
            'confidence': round(confidence, 3),
            'method': method
        }
    
    def _get_cluster_name(self, cluster_id: int) -> str:
        """Get descriptive name for cluster"""
        cluster_names = {
            0: "Security Conscious",
            1: "Average User", 
            2: "High Risk",
            3: "Training Needed",
            4: "Expert User",
            -1: "Anomaly/Outlier"
        }
        return cluster_names.get(cluster_id, f"Cluster_{cluster_id}")
    
    def get_cluster_characteristics(self) -> Dict:
        """Get characteristics of each cluster"""
        if not self.is_trained or not self.kmeans_model:
            return {}
        
        cluster_centers = self.kmeans_model.cluster_centers_
        characteristics = {}
        
        for i, center in enumerate(cluster_centers):
            characteristics[i] = {
                'cluster_name': self._get_cluster_name(i),
                'features': dict(zip(self.feature_names, center.tolist())),
                'description': self._generate_cluster_description(center)
            }
        
        return characteristics
    
    def _fallback_cluster_prediction(self, user_data: Dict) -> Dict:
        """Simple rule-based clustering when ML models not available"""
        success_rate = self._calculate_success_rate(user_data)
        failed_simulations = user_data.get('failed_simulations', 0)
        total_simulations = user_data.get('total_simulations', 0)
        
        # Simple rule-based clustering
        if success_rate >= 0.8 and failed_simulations <= 1:
            cluster_id = 0  # Security Conscious
            confidence = 0.7
        elif failed_simulations >= 3 or success_rate < 0.3:
            cluster_id = 2  # High Risk
            confidence = 0.8
        elif total_simulations == 0:
            cluster_id = 3  # Training Needed
            confidence = 0.6
        else:
            cluster_id = 1  # Average User
            confidence = 0.5
        
        return {
            'cluster_id': cluster_id,
            'cluster_name': self._get_cluster_name(cluster_id),
            'confidence': confidence,
            'method': 'fallback'
        }
    
    def _generate_cluster_description(self, center: np.ndarray) -> str:
        """Generate human-readable cluster description"""
        feature_dict = dict(zip(self.feature_names, center))
        
        # Simple rule-based description
        if feature_dict['simulation_success_rate'] > 0.8 and feature_dict['report_phishing_rate'] > 0.7:
            return "Highly security-aware users with excellent phishing detection skills"
        elif feature_dict['simulation_success_rate'] < 0.3 or feature_dict.get('quiz_success_rate', 0) < 0.4:
            return "High-risk users who frequently fail simulations and quizzes"
        elif feature_dict['training_engagement'] > 0.8 and feature_dict.get('feedback_participation_rate', 0) > 0.7:
            return "Engaged learners who actively participate in security training"
        elif feature_dict.get('missed_trainings_rate', 0) > 0.5:
            return "Users with poor training attendance requiring intervention"
        else:
            return "Average security awareness with room for improvement"
    
    def save_models(self, path: str = "ml/artifacts/clustering/"):
        """Save trained clustering models"""
        import os
        os.makedirs(path, exist_ok=True)
        
        if self.kmeans_model:
            joblib.dump(self.kmeans_model, f"{path}/kmeans_model.pkl")
        if self.dbscan_model:
            joblib.dump(self.dbscan_model, f"{path}/dbscan_model.pkl")
        
        joblib.dump(self.scaler, f"{path}/scaler.pkl")
        joblib.dump(self.feature_names, f"{path}/feature_names.pkl")
        joblib.dump(self.optimal_clusters, f"{path}/optimal_clusters.pkl")
    
    def load_models(self, path: str = "ml/artifacts/clustering/") -> bool:
        """Load pre-trained clustering models"""
        try:
            self.kmeans_model = joblib.load(f"{path}/kmeans_model.pkl")
            self.dbscan_model = joblib.load(f"{path}/dbscan_model.pkl")
            self.scaler = joblib.load(f"{path}/scaler.pkl")
            self.feature_names = joblib.load(f"{path}/feature_names.pkl")
            self.optimal_clusters = joblib.load(f"{path}/optimal_clusters.pkl")
            self.is_trained = True
            return True
        except Exception as e:
            print(f"Failed to load clustering models: {e}")
            return False

# Global instance
behavioral_clustering = BehavioralClustering()