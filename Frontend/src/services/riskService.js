import api from './apiService';

export const riskService = {
  getMyRiskScore: async () => {
    const response = await api.get('/api/ml/risk/my-score/');
    return response.data;
  },

  getMyRiskTrends: async (months = 6) => {
    const response = await api.get(`/api/ml/risk/my-trends/?months=${months}`);
    return response.data;
  },

  getDashboardData: async () => {
    const response = await api.get('/api/ml/risk/dashboard-data/');
    return response.data;
  },

  getOrganizationRiskOverview: async () => {
    const response = await api.get('/api/ml/risk/organization-overview/');
    return response.data;
  },

  getOrganizationRiskScore: async () => {
    const response = await api.get('/api/users/organization/risk-score/');
    return response.data;
  }
};