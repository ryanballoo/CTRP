import api from './apiService';

export const simulationService = {
  // Get all simulation assignments/tracking data
  async getSimulationData() {
    try {
      const response = await api.get('/api/simulations/track/');
      return response.data;
    } catch (error) {
      console.error('Failed to fetch simulation data:', error);
      throw error;
    }
  },

  // Get department performance based on real simulation results
  async getDepartmentPerformance() {
    try {
      // Get simulation assignments
      const response = await api.get('/api/simulations/track/');
      const assignments = response.data?.assignments || [];
      
      if (assignments.length === 0) {
        return [];
      }
      
      // Get user data to map departments
      const userResponse = await api.get('/api/analytics/organization-analytics/');
      const userActivities = userResponse.data?.user_activities || [];
      
      // Create user department mapping
      const userDeptMap = {};
      userActivities.forEach(user => {
        userDeptMap[user.userID] = user.department || 'Unknown';
      });
      
      // Process assignments to calculate department performance
      const departmentStats = {};
      
      assignments.forEach(assignment => {
        const targetUsers = assignment.targetUsers || [];
        const status = assignment.status || 'pending';
        
        targetUsers.forEach(userId => {
          const department = userDeptMap[userId] || 'Unknown';
          
          if (!departmentStats[department]) {
            departmentStats[department] = {
              department,
              users: new Set(),
              simulations: 0,
              successCount: 0,
              totalCount: 0
            };
          }
          
          departmentStats[department].users.add(userId);
          departmentStats[department].simulations += 1;
          departmentStats[department].totalCount += 1;
          
          // Count successful simulations based on status
          if (status === 'completed' || status === 'sent') {
            departmentStats[department].successCount += 1;
          }
        });
      });
      
      // Convert to array and calculate scores
      return Object.values(departmentStats).map(dept => ({
        department: dept.department,
        score: Math.round((dept.successCount / dept.totalCount) * 100) || 0,
        users: dept.users.size,
        simulations: dept.simulations,
        trend: dept.score > 80 ? 'up' : dept.score > 60 ? 'stable' : 'down'
      }));
      
    } catch (error) {
      console.error('Failed to fetch department performance:', error);
      throw error;
    }
  }
};

export default simulationService;