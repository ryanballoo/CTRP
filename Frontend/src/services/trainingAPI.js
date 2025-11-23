import api from './apiService';

export const trainingAPI = {
  // Get all training modules
  getModules: async () => {
    const response = await api.get('/api/training/modules/');
    return response.data;
  },

  // Get specific module
  getModule: async (moduleId) => {
    const response = await api.get(`/api/training/modules/${moduleId}/`);
    return response.data;
  },

  // Mark lesson as complete
  markLessonComplete: async (moduleId, lessonId) => {
    const response = await api.post('/api/training/lessons/complete/', {
      moduleId,
      lessonId
    });
    return response.data;
  },

  // Get user progress
  getUserProgress: async (moduleId = null) => {
    const url = moduleId ? `/api/training/progress/${moduleId}/` : '/api/training/progress/';
    const response = await api.get(url);
    return response.data;
  }
};