import apiService from './apiService';

const trainingService = {
  // Get available training modules
  getModules: async () => {
    try {
      const response = await apiService.get('/api/training/modules/');
      return response.data;
    } catch (error) {
      console.error('Error fetching training modules:', error);
      throw error;
    }
  },

  // Assign training to users
  assignTraining: async (userIds, moduleId, moduleTitle, dueDate = null) => {
    try {
      // Backend expects single userId, so take the first one from array
      const userId = Array.isArray(userIds) ? userIds[0] : userIds;
      const response = await apiService.post('/api/training/assign/', {
        userId,
        moduleId,
        moduleTitle,
        dueDate
      });
      return response.data;
    } catch (error) {
      console.error('Error assigning training:', error);
      throw error;
    }
  },

  // Get user's training assignments
  getUserAssignments: async () => {
    try {
      const response = await apiService.get('/api/training/assignments/');
      return response.data;
    } catch (error) {
      console.error('Error fetching user assignments:', error);
      throw error;
    }
  }
};

export default trainingService;