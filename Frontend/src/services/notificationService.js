import apiService from './apiService';

const notificationService = {
  // Get all notifications for current user
  getNotifications: async () => {
    try {
      const response = await apiService.get('/api/notifications/');
      return response.data;
    } catch (error) {
      console.error('Error fetching notifications:', error);
      throw error;
    }
  },

  // Mark specific notification as read
  markAsRead: async (notificationId) => {
    try {
      const response = await apiService.post(`/api/notifications/mark-read/${notificationId}/`);
      return response.data;
    } catch (error) {
      console.error('Error marking notification as read:', error);
      throw error;
    }
  },

  // Mark all notifications as read
  markAllAsRead: async () => {
    try {
      const response = await apiService.post('/api/notifications/mark-all-read/');
      return response.data;
    } catch (error) {
      console.error('Error marking all notifications as read:', error);
      throw error;
    }
  }
};

export default notificationService;