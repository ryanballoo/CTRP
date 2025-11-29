import { useState, useEffect, useCallback } from 'react';
import { riskService } from '../services/riskService';
import { getEmployeeList } from '../services/employeeService';

// Mock API service - COMMENTED OUT - Using real API data only
// const mockApiService = {
//   fetchDashboardData: () => {
//     return new Promise((resolve) => {
//       setTimeout(() => {
//         // Mock data removed - using real API only
//         resolve({});
//       }, 500);
//     });
//   }
// };

/**
 * Custom hook for managing dashboard data with real-time updates
 * 
 * Features:
 * - Auto-refresh functionality with configurable intervals
 * - Manual refresh capability
 * - Loading states management
 * - Error handling
 * - Future-ready for real API integration
 * 
 * Usage:
 * const { data, loading, error, refresh, lastUpdated, autoRefresh, toggleAutoRefresh, setRefreshInterval } = useDashboardData();
 */
export const useDashboardData = (initialInterval = 30000) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [refreshInterval, setRefreshInterval] = useState(initialInterval);

  // Manual refresh function
  const refresh = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Try to get real dashboard data first, fallback to mock
      let result;
      try {
        const dashboardData = await riskService.getDashboardData();
        const organizationData = await riskService.getOrganizationRiskOverview();
        const organizationRiskScore = await riskService.getOrganizationRiskScore();
        const employeeResponse = await getEmployeeList();
        const employeeCount = employeeResponse.data?.data?.employees?.length || 0;
        
        // Filter out security admin from organization risk overview
        const employeesOnly = organizationData.organization_risk_overview?.filter(user => 
          user.role === 'EMPLOYEE' || (!user.role && user.userID !== 'admin')
        ) || [];
        
        // Recalculate risk scores excluding security admin
        const recalculateRiskDistribution = (employees) => {
          if (!employees.length) return { low: 0, medium: 0, high: 0, low_count: 0, medium_count: 0, high_count: 0 };
          
          let lowCount = 0, mediumCount = 0, highCount = 0;
          employees.forEach(emp => {
            const riskScore = emp.current_risk_score || 0;
            if (riskScore <= 30) lowCount++;
            else if (riskScore <= 70) mediumCount++;
            else highCount++;
          });
          
          const total = employees.length;
          return {
            low: total > 0 ? (lowCount / total * 100) : 0,
            medium: total > 0 ? (mediumCount / total * 100) : 0,
            high: total > 0 ? (highCount / total * 100) : 0,
            low_count: lowCount,
            medium_count: mediumCount,
            high_count: highCount
          };
        };
        
        const employeeRiskDistribution = recalculateRiskDistribution(employeesOnly);
        const avgRiskScore = employeesOnly.length > 0 ? 
          employeesOnly.reduce((sum, emp) => sum + (emp.current_risk_score || 0), 0) / employeesOnly.length : 0;
        
        // Use calculated average risk score from actual employees
        const orgRiskScore = Math.round(avgRiskScore);
        const orgRiskLevel = orgRiskScore >= 70 ? 'HIGH' : orgRiskScore >= 40 ? 'MEDIUM' : 'LOW';
        
        // The API returns data directly, not nested under data property
        result = {
          userProgress: dashboardData.userProgress || {
            modules: [],
            averageProgress: 0,
            totalModules: 0,
            activeUsers: employeeCount
          },
          systemAlerts: dashboardData.systemAlerts || {
            totalAlerts: 0,
            criticalAlerts: 0,
            resolvedToday: 0,
            alertTypes: { phishing: 0, malware: 0, dataBreach: 0, suspicious: 0 }
          },
          riskScores: {
            overallRisk: orgRiskScore,
            level: orgRiskLevel,
            distribution: employeeRiskDistribution,
            trend: 'stable',
            recommendations: organizationData.recommendations || []
          },
          metrics: {
            activeUsers: employeeCount,
            recentAlerts: dashboardData.systemAlerts?.totalAlerts || 0,
            overallRisk: orgRiskScore,
            simulationsToday: dashboardData.metrics?.simulationsToday || 0,
            trainingCompleted: dashboardData.metrics?.trainingCompleted || 0,
            lastUpdated: new Date().toISOString()
          }
        };
      } catch (error) {
        console.warn('Failed to fetch real dashboard data:', error);
        // result = await mockApiService.fetchDashboardData();
        throw error; // Don't use mock data, let error bubble up
      }
      
      setData(result);
      setLastUpdated(new Date());
    } catch (err) {
      console.error('Failed to fetch dashboard data:', err);
      setError(err.message || 'Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  }, []);

  // Initial data load
  useEffect(() => {
    refresh();
  }, [refresh]);

  // Auto-refresh functionality
  useEffect(() => {
    if (!autoRefresh || !refreshInterval) return;

    const interval = setInterval(() => {
      if (!loading) { // Don't refresh if already loading
        refresh();
      }
    }, refreshInterval);

    return () => clearInterval(interval);
  }, [autoRefresh, refreshInterval, loading, refresh]);

  // Toggle auto-refresh
  const toggleAutoRefresh = useCallback(() => {
    setAutoRefresh(prev => !prev);
  }, []);

  return {
    data,
    loading,
    error,
    refresh,
    lastUpdated,
    autoRefresh,
    toggleAutoRefresh,
    refreshInterval,
    setRefreshInterval
  };
};

export default useDashboardData;