import { useState, useEffect, useCallback } from 'react';
import { riskService } from '../services/riskService';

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
        

        
        // The API returns data directly, not nested under data property
        result = {
          userProgress: dashboardData.userProgress || {
            modules: [],
            averageProgress: 0,
            totalModules: 0,
            activeUsers: organizationData.total_users || 0
          },
          systemAlerts: dashboardData.systemAlerts || {
            totalAlerts: 0,
            criticalAlerts: 0,
            resolvedToday: 0,
            alertTypes: { phishing: 0, malware: 0, dataBreach: 0, suspicious: 0 }
          },
          riskScores: {
            overallRisk: organizationData.riskScores?.overallRisk || dashboardData.riskScores?.overallRisk || 0,
            level: organizationData.riskScores?.level || dashboardData.riskScores?.level || 'Medium',
            distribution: {
              low: organizationData.riskScores?.distribution?.low || dashboardData.riskScores?.distribution?.low || 0,
              medium: organizationData.riskScores?.distribution?.medium || dashboardData.riskScores?.distribution?.medium || 0,
              high: organizationData.riskScores?.distribution?.high || dashboardData.riskScores?.distribution?.high || 0,
              low_count: Math.round((organizationData.riskScores?.distribution?.low || 0) * (organizationData.total_users || 0) / 100),
              medium_count: Math.round((organizationData.riskScores?.distribution?.medium || 0) * (organizationData.total_users || 0) / 100),
              high_count: Math.round((organizationData.riskScores?.distribution?.high || 0) * (organizationData.total_users || 0) / 100)
            },
            trend: 'stable',
            recommendations: organizationData.recommendations || []
          },
          metrics: {
            activeUsers: organizationData.total_users || dashboardData.metrics?.activeUsers || 0,
            recentAlerts: dashboardData.systemAlerts?.totalAlerts || 0,
            overallRisk: organizationData.riskScores?.overallRisk || dashboardData.riskScores?.overallRisk || 0,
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