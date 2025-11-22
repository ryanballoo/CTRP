import api from './apiService';

export const quizService = {
  submitQuizResult: async (quizData) => {
    const response = await api.post('/api/quiz/submit/', quizData);
    return response.data;
  },

  getQuizResults: async () => {
    const response = await api.get('/api/quiz/results/');
    return response.data;
  },

  getUserTrainingStats: async () => {
    const response = await api.get('/api/quiz/stats/');
    return response.data;
  }
};