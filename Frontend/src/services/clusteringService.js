import api from './apiService';

export const clusteringService = {
  // Get organization-wide cluster analysis
  getOrganizationClusters: async () => {
    const response = await api.get('/api/ml/clustering/organization/');
    return response.data;
  },

  // Get cluster insights and characteristics
  getClusterInsights: async () => {
    const response = await api.get('/api/ml/clustering/insights/');
    return response.data;
  },

  // Analyze individual user cluster
  analyzeUserCluster: async (userID) => {
    const response = await api.post('/api/ml/clustering/analyze/', { userID });
    return response.data;
  }
};