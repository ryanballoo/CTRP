// Frontend/src/services/employeeService.js
import api from "./apiService";

/**
 * Employee Service - API calls for employee management
 * Handles communication with backend employee endpoints
 * Uses JWT authentication automatically via apiService interceptor
 */

/**
 * Fetch all employees under the admin's organization
 * @param {Object} params - Query parameters for filtering
 * @param {string} params.department - Filter by department
 * @param {string} params.search - Search term for name/email
 * @param {string} params.status - Filter by account status (ACTIVE, INACTIVE, DISABLED)
 * @returns {Promise} API response with employee list and metadata
 */
export const getEmployeeList = async (params = {}) => {
  try {
    const queryParams = new URLSearchParams();
    
    // Add query parameters if provided
    if (params.department && params.department !== 'all') {
      queryParams.append('department', params.department);
    }
    
    if (params.search && params.search.trim()) {
      queryParams.append('search', params.search.trim());
    }
    
    if (params.status && params.status !== 'all') {
      queryParams.append('status', params.status);
    }
    
    const queryString = queryParams.toString();
    const endpoint = queryString ? `/api/users/employees/?${queryString}` : '/api/users/employees/';
    
    const response = await api.get(endpoint);
    return response;
  } catch (error) {
    console.error('Error fetching employee list:', error);
    throw error;
  }
};

/**
 * Get employee details by ID (future enhancement)
 * @param {string} employeeId - Employee ID
 * @returns {Promise} API response with detailed employee data
 */
export const getEmployeeDetails = async (employeeId) => {
  try {
    const response = await api.get(`/api/users/employees/${employeeId}/`);
    return response;
  } catch (error) {
    console.error('Error fetching employee details:', error);
    throw error;
  }
};

/**
 * Update employee status (future enhancement - placeholder)
 * @param {string} employeeId - Employee ID
 * @param {string} action - Action to perform (activate, deactivate, disable)
 * @returns {Promise} API response
 */
export const updateEmployeeStatus = async (employeeId, action) => {
  try {
    const response = await api.patch(`/api/users/employees/${employeeId}/status/`, {
      action: action
    });
    return response;
  } catch (error) {
    console.error('Error updating employee status:', error);
    throw error;
  }
};

/**
 * Bulk import employees via CSV (existing functionality integration)
 * @param {File} csvFile - CSV file containing employee data
 * @returns {Promise} API response with import results
 */
export const importEmployeesCSV = async (csvFile) => {
  try {
    const formData = new FormData();
    formData.append('csv_file', csvFile);
    
    const response = await api.post('/api/users/import-employees/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response;
  } catch (error) {
    console.error('Error importing employees CSV:', error);
    throw error;
  }
};

/**
 * Export employee data (future enhancement - placeholder)
 * @param {Object} filters - Same filters as getEmployeeList
 * @returns {Promise} API response with CSV data
 */
export const exportEmployeeData = async (filters = {}) => {
  try {
    const queryParams = new URLSearchParams();
    
    if (filters.department && filters.department !== 'all') {
      queryParams.append('department', filters.department);
    }
    
    if (filters.search && filters.search.trim()) {
      queryParams.append('search', filters.search.trim());
    }
    
    if (filters.status && filters.status !== 'all') {
      queryParams.append('status', filters.status);
    }
    
    const queryString = queryParams.toString();
    const endpoint = queryString ? `/api/users/employees/export/?${queryString}` : '/api/users/employees/export/';
    
    const response = await api.get(endpoint, {
      responseType: 'blob', // For file download
    });
    return response;
  } catch (error) {
    console.error('Error exporting employee data:', error);
    throw error;
  }
};

/**
 * Get employee statistics (future enhancement - placeholder)
 * @returns {Promise} API response with employee statistics
 */
export const getEmployeeStats = async () => {
  try {
    const response = await api.get('/api/users/employees/stats/');
    return response;
  } catch (error) {
    console.error('Error fetching employee statistics:', error);
    throw error;
  }
};

// Default export for convenience
const employeeService = {
  getEmployeeList,
  getEmployeeDetails,
  updateEmployeeStatus,
  importEmployeesCSV,
  exportEmployeeData,
  getEmployeeStats
};

export default employeeService;