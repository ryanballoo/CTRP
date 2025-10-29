import { useState, useEffect, useCallback } from 'react';
import { riskService } from '../services/riskService';

// Mock API service - will be replaced with real API later
const mockApiService = {
  fetchDashboardData: () => {
    return new Promise((resolve) => {
      setTimeout(() => {
        // Get real risk assessment from localStorage if available
        const storedRiskAssessment = localStorage.getItem('riskAssessment');
        let riskData = null;
        
        if (storedRiskAssessment) {
          try {
            riskData = JSON.parse(storedRiskAssessment);
          } catch (e) {
            console.warn('Failed to parse stored risk assessment:', e);
          }
        }
        
        resolve({
          userProgress: {
            modules: [
              { 
                id: 'email-security', 
                name: 'Email Security', 
                completed: Math.floor(Math.random() * 20) + 70, // 70-90%
                totalUsers: 247,
                completedUsers: Math.floor(Math.random() * 50) + 180
              },
              { 
                id: 'password-mgmt', 
                name: 'Password Mgmt', 
                completed: Math.floor(Math.random() * 20) + 55, // 55-75%
                totalUsers: 247,
                completedUsers: Math.floor(Math.random() * 40) + 140
              },
              { 
                id: 'phishing-awareness', 
                name: 'Phishing Awareness', 
                completed: Math.floor(Math.random() * 15) + 40, // 40-55%
                totalUsers: 247,
                completedUsers: Math.floor(Math.random() * 35) + 100
              },
              { 
                id: 'data-protection', 
                name: 'Data Protection', 
                completed: Math.floor(Math.random() * 15) + 25, // 25-40%
                totalUsers: 247,
                completedUsers: Math.floor(Math.random() * 30) + 60
              }
            ],
            averageProgress: Math.floor(Math.random() * 10) + 60, // 60-70%
            totalModules: 4,
            activeUsers: Math.floor(Math.random() * 20) + 230 // 230-250
          },
          
          systemAlerts: {
            totalAlerts: Math.floor(Math.random() * 5) + 8, // 8-13
            criticalAlerts: Math.floor(Math.random() * 3) + 1, // 1-4
            resolvedToday: Math.floor(Math.random() * 8) + 5, // 5-13
            alertTypes: {
              phishing: Math.floor(Math.random() * 4) + 3,
              malware: Math.floor(Math.random() * 2) + 1,
              dataBreach: Math.floor(Math.random() * 2) + 0,
              suspicious: Math.floor(Math.random() * 3) + 2
            }
          },
          
          riskScores: riskData ? {
            overallRisk: riskData.risk_score || 0,
            level: riskData.risk_level || 'Unknown',
            recommendations: riskData.recommendations || [],
            distribution: {
              // Create distribution based on actual risk score
              low: riskData.risk_score <= 30 ? 100 : (riskData.risk_score <= 50 ? 20 : 10),
              medium: riskData.risk_score > 30 && riskData.risk_score <= 70 ? 100 : (riskData.risk_score <= 30 ? 80 : 30),
              high: riskData.risk_score > 70 ? 100 : (riskData.risk_score > 50 ? 70 : 10)
            },
            trend: 'stable', // Default to stable for new assessments
            riskFactors: [
              { factor: 'Overall Assessment', score: riskData.risk_score || 0 },
              { factor: 'Security Level', score: riskData.risk_level === 'High' ? 80 : riskData.risk_level === 'Medium' ? 50 : 20 }
            ]
          } : {
            overallRisk: parseFloat((Math.random() * 1.5 + 5.5).toFixed(1)), // 5.5-7.0
            distribution: {
              low: Math.floor(Math.random() * 10) + 55, // 55-65%
              medium: Math.floor(Math.random() * 8) + 25, // 25-33%
              high: Math.floor(Math.random() * 8) + 10  // 10-18%
            },
            trend: Math.random() > 0.6 ? 'improving' : 'stable',
            riskFactors: [
              { factor: 'Phishing Susceptibility', score: Math.floor(Math.random() * 30) + 40 },
              { factor: 'Password Strength', score: Math.floor(Math.random() * 25) + 70 },
              { factor: 'Security Awareness', score: Math.floor(Math.random() * 20) + 60 }
            ]
          },
          
          metrics: {
            activeUsers: Math.floor(Math.random() * 20) + 230, // 230-250
            recentAlerts: Math.floor(Math.random() * 5) + 8, // 8-13
            overallRisk: riskData ? riskData.risk_score : parseFloat((Math.random() * 1.5 + 5.5).toFixed(1)), // Use real risk score or fallback to mock
            simulationsToday: Math.floor(Math.random() * 3) + 2, // 2-5
            trainingCompleted: Math.floor(Math.random() * 15) + 25, // 25-40
            lastUpdated: new Date().toISOString()
          }
        });
      }, Math.random() * 1000 + 500); // 500-1500ms delay to simulate API
    });
  }
};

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
        console.warn('Failed to fetch real dashboard data, using mock:', error);
        result = await mockApiService.fetchDashboardData();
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