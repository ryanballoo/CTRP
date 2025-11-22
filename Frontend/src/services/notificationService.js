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
  },

  // Delete specific notification
  deleteNotification: async (notificationId) => {
    try {
      const response = await apiService.delete(`/api/notifications/delete/${notificationId}/`);
      return response.data;
    } catch (error) {
      console.error('Error deleting notification:', error);
      throw error;
    }
  },

  // Delete all notifications
  deleteAllNotifications: async () => {
    try {
      const response = await apiService.delete('/api/notifications/delete-all/');
      return response.data;
    } catch (error) {
      console.error('Error deleting all notifications:', error);
      throw error;
    }
  }
};

export default notificationService;