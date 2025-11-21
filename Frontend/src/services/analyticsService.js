import api from './apiService';

export const analyticsService = {
  /**
   * Get organization analytics for admin dashboard
   */
  getOrganizationAnalytics: async () => {
    try {
      const response = await api.get('/analytics/organization-analytics/');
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
      const response = await api.get('/analytics/user-analytics/');
      return response.data;
    } catch (error) {
      console.error('Error fetching user analytics:', error);
      throw error;
    }
  }
};