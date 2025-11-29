// Frontend/src/services/employeeAnalyticsService.js
import api from "./apiService";

/**
 * Employee Analytics Service - API calls for employee analytics and tracking
 * Integrates with Django employee analytics backend
 */

/**
 * Get organization-wide employee analytics dashboard
 * @param {string} organizationId - Organization ID (optional, uses user's org if not provided)
 * @returns {Promise} Organization analytics data
 */
export const getOrganizationAnalytics = async (organizationId = null) => {
  try {
    const params = organizationId ? `?organization_id=${organizationId}` : '';
    const url = `/track/analytics/organization/dashboard/${params}`;
    console.log('🔍 [EmployeeAnalyticsService] Fetching organization analytics from:', url);
    const response = await api.get(url);
    console.log('✅ [EmployeeAnalyticsService] Organization analytics response:', response);
    console.log('📊 [EmployeeAnalyticsService] Response data:', response.data);
    return response.data; // Return actual data instead of full axios response
  } catch (error) {
    console.error('❌ [EmployeeAnalyticsService] Error fetching organization analytics:', error);
    throw error;
  }
};

/**
 * Get detailed analytics for a specific employee
 * @param {string} employeeId - Employee ID
 * @returns {Promise} Employee detailed analytics
 */
export const getEmployeeAnalytics = async (employeeId) => {
  try {
    const response = await api.get(`/track/analytics/employee/${employeeId}/`);
    return response;
  } catch (error) {
    console.error('Error fetching employee analytics:', error);
    throw error;
  }
};

/**
 * Get high-risk employees for organization
 * @param {number} limit - Number of high-risk employees to return
 * @returns {Promise} List of high-risk employees
 */
export const getHighRiskEmployees = async (limit = 10) => {
  try {
    const url = `/track/analytics/organization/high-risk-employees/?limit=${limit}`;
    console.log('🔍 [EmployeeAnalyticsService] Fetching high-risk employees from:', url);
    const response = await api.get(url);
    console.log('✅ [EmployeeAnalyticsService] High-risk employees response:', response);
    console.log('📊 [EmployeeAnalyticsService] High-risk data:', response.data);
    return response.data; // Return actual data instead of full axios response
  } catch (error) {
    console.error('❌ [EmployeeAnalyticsService] Error fetching high-risk employees:', error);
    throw error;
  }
};

/**
 * Process employee interaction risk (for tracking new interactions)
 * @param {Object} interactionData - Employee interaction data
 * @returns {Promise} Risk processing result
 */
export const processEmployeeInteractionRisk = async (interactionData) => {
  try {
    const response = await api.post('/track/analytics/employee/interaction-risk/', interactionData);
    return response;
  } catch (error) {
    console.error('Error processing employee interaction risk:', error);
    throw error;
  }
};

/**
 * Get all participants who interacted with a specific simulation
 * @param {string} simulationId - Simulation ID
 * @returns {Promise} List of participants with interaction details
 */
export const getSimulationParticipants = async (simulationId) => {
  try {
    const url = `/track/analytics/simulation/${simulationId}/participants/`;
    console.log('🔍 [EmployeeAnalyticsService] Fetching simulation participants from:', url);
    const response = await api.get(url);
    console.log('✅ [EmployeeAnalyticsService] Simulation participants response:', response);
    return response.data;
  } catch (error) {
    console.error('❌ [EmployeeAnalyticsService] Error fetching simulation participants:', error);
    throw error;
  }
};

/**
 * Get recent simulations for the organization
 * @param {number} limit - Number of recent simulations to fetch (default: 5)
 * @returns {Promise} Recent simulations data
 */
export const getRecentSimulations = async (limit = 5) => {
  try {
    const url = `/track/analytics/recent-simulations/?limit=${limit}`;
    console.log('🔍 [EmployeeAnalyticsService] Fetching recent simulations from:', url);
    const response = await api.get(url);
    console.log('✅ [EmployeeAnalyticsService] Recent simulations response:', response);
    return response.data;
  } catch (error) {
    console.error('❌ [EmployeeAnalyticsService] Error fetching recent simulations:', error);
    throw error;
  }
};

/**
 * Get employee interaction history over the past N months
 * @param {number} months - Number of months to look back (default: 6)
 * @returns {Promise} Employee interaction history data
 */
export const getEmployeeInteractionHistory = async (months = 6) => {
  try {
    const url = `/track/analytics/employee-history/?months=${months}`;
    console.log('🔍 [EmployeeAnalyticsService] Fetching employee interaction history from:', url);
    const response = await api.get(url);
    console.log('✅ [EmployeeAnalyticsService] Employee interaction history response:', response);
    return response.data;
  } catch (error) {
    console.error('❌ [EmployeeAnalyticsService] Error fetching employee interaction history:', error);
    throw error;
  }
};

/**
 * Get department-specific analytics
 * @param {string} department - Department name
 * @param {string} organizationId - Organization ID (optional)
 * @returns {Promise} Department analytics data
 */
export const getDepartmentAnalytics = async (department, organizationId = null) => {
  try {
    // Note: This would require adding a new endpoint to Django backend
    const params = new URLSearchParams({ department });
    if (organizationId) params.append('organization_id', organizationId);
    
    const response = await api.get(`/track/analytics/department/?${params}`);
    return response;
  } catch (error) {
    console.error('Error fetching department analytics:', error);
    throw error;
  }
};

/**
 * Get employee analytics heatmap data for visualization
 * @param {string} organizationId - Organization ID (optional)
 * @param {string} timeframe - Timeframe for data ('7d', '30d', '90d')
 * @returns {Promise} Heatmap visualization data
 */
export const getEmployeeHeatmapData = async (organizationId = null, timeframe = '30d') => {
  try {
    const response = await getOrganizationAnalytics(organizationId);
    
    // Transform the data for heatmap visualization
    const heatmapData = {
      employees: [],
      departments: [],
      riskLevels: {
        low: [],
        medium: [],
        high: [],
        critical: []
      },
      interactionMetrics: {
        totalEmployees: 0,
        totalCampaigns: 0,
        avgOpenRate: 0,
        avgClickRate: 0
      }
    };

    if (response.success && response.data) {
      const orgData = response.data;
      
      heatmapData.interactionMetrics = {
        totalEmployees: orgData.total_employees || 0,
        totalCampaigns: orgData.total_campaigns || 0,
        avgOpenRate: orgData.avg_open_rate || 0,
        avgClickRate: orgData.avg_click_rate || 0
      };

      // Transform departments data for heatmap
      if (orgData.departments && Array.isArray(orgData.departments)) {
        heatmapData.departments = orgData.departments.map(dept => ({
          name: dept.employee_department,
          employeeCount: dept.employee_count,
          openRate: dept.open_rate || 0,
          clickRate: dept.click_rate || 0,
          riskLevel: calculateDepartmentRisk(dept.open_rate, dept.click_rate)
        }));
      }
    }

    return { success: true, data: heatmapData };
  } catch (error) {
    console.error('Error fetching employee heatmap data:', error);
    throw error;
  }
};

/**
 * Get real-time employee analytics for live dashboard updates
 * @returns {Promise} Real-time analytics data
 */
export const getRealTimeEmployeeAnalytics = async () => {
  try {
    // Fetch multiple analytics endpoints for comprehensive real-time view
    const [orgAnalytics, highRiskEmployees] = await Promise.all([
      getOrganizationAnalytics(),
      getHighRiskEmployees(5)
    ]);

    const realTimeData = {
      timestamp: new Date().toISOString(),
      organization: orgAnalytics.success ? orgAnalytics.data : null,
      highRiskEmployees: highRiskEmployees.success ? highRiskEmployees.data : [],
      alerts: generateRecentAlerts(orgAnalytics.data),
      trends: calculateTrends(orgAnalytics.data)
    };

    return { success: true, data: realTimeData };
  } catch (error) {
    console.error('Error fetching real-time employee analytics:', error);
    throw error;
  }
};

/**
 * Generate simulation dots for heatmap visualization
 * @param {Object} analyticsData - Analytics data from backend
 * @returns {Array} Array of simulation dots with positions and colors
 */
export const generateSimulationDots = (analyticsData) => {
  // Handle both old format (departments) and new format (department_analytics)
  const departments = analyticsData?.department_analytics || analyticsData?.departments;
  
  if (!analyticsData || !departments) {
    return []; // No data - return empty array
  }

  const dots = [];
  let dotId = 0;

  departments.forEach((dept, deptIndex) => {
    const employeeCount = dept.employee_count || 1;
    const openRate = dept.open_rate || 0;
    const clickRate = dept.click_rate || 0;

    // Create dots for each department based on employee count and risk metrics
    for (let i = 0; i < Math.min(employeeCount, 10); i++) {
      const riskScore = (openRate + clickRate) / 2;
      let color = '#6b7280'; // Default gray
      let type = 'Normal';

      if (riskScore > 0.8) {
        color = '#ef4444'; // Red for high risk
        type = 'High Risk';
      } else if (riskScore > 0.6) {
        color = '#f97316'; // Orange for medium-high risk
        type = 'Medium-High Risk';
      } else if (riskScore > 0.4) {
        color = '#f59e0b'; // Yellow for medium risk
        type = 'Medium Risk';
      } else if (riskScore > 0.2) {
        color = '#0ea5e9'; // Blue for low-medium risk
        type = 'Low-Medium Risk';
      } else {
        color = '#10b981'; // Green for low risk
        type = 'Low Risk';
      }

      // Handle both old and new field names for department
      const departmentName = dept.department || dept.employee_department;
      
      dots.push({
        id: dotId++,
        x: Math.random() * 80 + 10, // 10-90% to stay within bounds
        y: Math.random() * 60 + 20, // 20-80% to stay within bounds
        color: color,
        type: type,
        department: departmentName,
        riskScore: riskScore,
        employeeId: `EMP-${departmentName}-${i+1}`,
        metadata: {
          openRate: openRate,
          clickRate: clickRate,
          department: departmentName
        }
      });
    }
  });

  return dots;
};



/**
 * Calculate department risk level based on interaction rates
 */
const calculateDepartmentRisk = (openRate, clickRate) => {
  const riskScore = (openRate * 0.3) + (clickRate * 0.7); // Weight clicks higher than opens
  
  if (riskScore > 0.7) return 'critical';
  if (riskScore > 0.5) return 'high';
  if (riskScore > 0.3) return 'medium';
  return 'low';
};

/**
 * Generate recent alerts from analytics data
 */
const generateRecentAlerts = (analyticsData) => {
  if (!analyticsData) return [];

  const alerts = [];
  
  // Generate alerts based on departments with high risk
  if (analyticsData.departments) {
    analyticsData.departments.forEach(dept => {
      if (dept.click_rate > 0.5) {
        alerts.push({
          id: `alert-${dept.employee_department}`,
          type: 'High Click Rate',
          department: dept.employee_department,
          severity: 'High',
          message: `${dept.employee_department} department has ${(dept.click_rate * 100).toFixed(1)}% click rate`,
          timestamp: new Date().toISOString()
        });
      }
    });
  }

  return alerts.slice(0, 5); // Return top 5 alerts
};

/**
 * Calculate trends from analytics data
 */
const calculateTrends = (analyticsData) => {
  if (!analyticsData) return {};

  return {
    employeeTrend: analyticsData.total_employees || 0,
    campaignTrend: analyticsData.total_campaigns || 0,
    riskTrend: analyticsData.avg_risk_score || 0,
    engagementTrend: analyticsData.avg_open_rate || 0
  };
};

const employeeAnalyticsService = {
  getOrganizationAnalytics,
  getEmployeeAnalytics,
  getHighRiskEmployees,
  processEmployeeInteractionRisk,
  getDepartmentAnalytics,
  getEmployeeHeatmapData,
  getRealTimeEmployeeAnalytics,
  generateSimulationDots,
  getSimulationParticipants,
  getRecentSimulations,
  getEmployeeInteractionHistory
};

export default employeeAnalyticsService;