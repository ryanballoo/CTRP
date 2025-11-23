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
 * Delete multiple employees by their IDs
 * @param {Array} employeeIDs - Array of employee IDs to delete
 * @returns {Promise} API response confirming deletion
 */
export const deleteEmployees = async (employeeIDs) => {
  try {
    if (!employeeIDs || !Array.isArray(employeeIDs) || employeeIDs.length === 0) {
      throw new Error('Employee IDs array is required and cannot be empty');
    }

    // For large batches, process in chunks to avoid timeouts
    const BATCH_SIZE = 500;
    if (employeeIDs.length > BATCH_SIZE) {
      console.log(`Processing ${employeeIDs.length} deletions in batches of ${BATCH_SIZE}`);
      
      const results = [];
      for (let i = 0; i < employeeIDs.length; i += BATCH_SIZE) {
        const batch = employeeIDs.slice(i, i + BATCH_SIZE);
        console.log(`Deleting batch ${Math.floor(i/BATCH_SIZE) + 1} of ${Math.ceil(employeeIDs.length/BATCH_SIZE)} (${batch.length} employees)`);
        
        const batchResponse = await api.delete('/api/users/employees/delete/', {
          data: { employeeIDs: batch }
        });
        results.push(batchResponse);
      }
      
      // Combine results
      const combinedResponse = {
        data: {
          success: results.every(r => r.data.success),
          message: `Processed ${employeeIDs.length} employees in ${results.length} batches`,
          summary: {
            total_requested: employeeIDs.length,
            successful_deletions: results.reduce((sum, r) => sum + (r.data.summary?.successful_deletions || 0), 0),
            failed_deletions: results.reduce((sum, r) => sum + (r.data.summary?.failed_deletions || 0), 0)
          },
          batch_results: results.map(r => r.data)
        }
      };
      
      return combinedResponse;
    }

    // Single batch for smaller requests
    const response = await api.delete('/api/users/employees/delete/', {
      data: { employeeIDs }
    });
    return response;
  } catch (error) {
    console.error('Error deleting employees:', error);
    throw error;
  }
};

/**
 * Delete admin account (critical operation)
 * This will delete the admin and all associated organizational data
 * Requires confirmation string to prevent accidental deletion
 * @param {string} confirmation - Must be "DELETE_MY_ACCOUNT"
 * @returns {Promise} API response confirming deletion
 */
export const deleteAdminAccount = async (confirmation = "DELETE_MY_ACCOUNT") => {
  try {
    const response = await api.delete('/api/users/admin/delete/', {
      data: { confirmation }
    });
    return response;
  } catch (error) {
    console.error('Error deleting admin account:', error);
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
  deleteEmployees,
  deleteAdminAccount,
  getEmployeeStats
};

export default employeeService;