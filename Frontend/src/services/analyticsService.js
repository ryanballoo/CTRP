import api from './apiService';

export const analyticsService = {
  /**
   * Get organization analytics for admin dashboard
   */
  getOrganizationAnalytics: async () => {
    try {
      const response = await api.get('/api/analytics/organization-analytics/');
      return response.data;
    } catch (error) {
      console.error('Error fetching organization analytics:', error);
      throw error;
    }
  },

  /**
   * Get current user analytics
   */
  getUserAnalytics: async () => {
    try {
      const response = await api.get('/api/analytics/user-analytics/');
      return response.data;
    } catch (error) {
      console.error('Error fetching user analytics:', error);
      throw error;
    }
  },

  /**
   * Debug analytics data
   */
  debugAnalytics: async () => {
    try {
      const response = await api.get('/api/analytics/debug/');
      return response.data;
    } catch (error) {
      console.error('Error fetching debug analytics:', error);
      throw error;
    }
  }
,
  /**
   * Get per-module latest quiz performance for organization (admin-only)
   */
  getModulePerformance: async () => {
    try {
      const response = await api.get('/api/analytics/module-performance/');
      return response.data;
    } catch (error) {
      console.error('Error fetching module performance:', error);
      throw error;
    }
  }
,
  /**
   * Get per-module latest quiz performance for current user (self view)
   */
  getMyModulePerformance: async () => {
    try {
      const response = await api.get('/api/analytics/module-performance/self/');
      return response.data;
    } catch (error) {
      console.error('Error fetching my module performance:', error);
      throw error;
    }
  }
};