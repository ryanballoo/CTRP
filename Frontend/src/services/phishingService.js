/**
 * Phishing Simulation Service
 * ===========================
 * 
 * Frontend service for managing phishing email simulations powered by LLaMA 3
 * Connects to the Django REST API backend for AI-generated phishing content
 */

import api from './apiService';

class PhishingSimulationService {
  constructor() {
    this.baseURL = '/api/ml/phishing';
  }

  /**
   * Test connection to phishing API and get health status
   */
  async testConnection() {
    try {
      const response = await api.get(`${this.baseURL}/test-connection/`);
      return {
        success: true,
        data: response.data,
        message: 'Phishing API connection successful'
      };
    } catch (error) {
      console.error('Phishing API connection failed:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to connect to phishing API'
      };
    }
  }

  /**
   * Generate a new phishing email using LLaMA 3
   * @param {Object} params - Generation parameters
   * @param {string} params.prompt_type - Type of prompt (template, scenario, custom)
   * @param {string} params.industry - Target industry context
   * @param {string} params.urgency_level - Urgency level (low, medium, high)
   * @param {string} params.company_name - Target company name
   * @param {string} [params.custom_prompt] - Custom prompt for generation
   */
  async generatePhishingEmail(params) {
    try {
      const response = await api.post(`${this.baseURL}/generate/`, params);
      return {
        success: true,
        data: response.data,
        message: 'Phishing email generated successfully'
      };
    } catch (error) {
      console.error('Phishing email generation failed:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to generate phishing email'
      };
    }
  }

  /**
   * Get list of generated phishing emails
   * @param {Object} filters - Optional filters
   */
  async getPhishingEmails(filters = {}) {
    try {
      const queryParams = new URLSearchParams(filters).toString();
      const url = queryParams ? `${this.baseURL}/?${queryParams}` : `${this.baseURL}/`;
      
      const response = await api.get(url);
      return {
        success: true,
        data: response.data,
        message: 'Phishing emails retrieved successfully'
      };
    } catch (error) {
      console.error('Failed to retrieve phishing emails:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to retrieve phishing emails'
      };
    }
  }

  /**
   * Get details of a specific phishing email
   * @param {string} simulationId - Simulation ID
   */
  async getPhishingEmailDetails(simulationId) {
    try {
      const response = await api.get(`${this.baseURL}/${simulationId}/`);
      return {
        success: true,
        data: response.data,
        message: 'Phishing email details retrieved successfully'
      };
    } catch (error) {
      console.error('Failed to retrieve phishing email details:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to retrieve phishing email details'
      };
    }
  }

  /**
   * Approve a generated phishing email for use in simulations
   * @param {string} simulationId - Simulation ID
   */
  async approvePhishingEmail(simulationId) {
    try {
      const response = await api.post(`${this.baseURL}/${simulationId}/approve/`);
      return {
        success: true,
        data: response.data,
        message: 'Phishing email approved successfully'
      };
    } catch (error) {
      console.error('Failed to approve phishing email:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to approve phishing email'
      };
    }
  }

  /**
   * Launch a phishing simulation to target users/groups
   * @param {Object} launchParams - Launch configuration
   * @param {string} launchParams.simulationId - ID of approved phishing email
   * @param {Array} launchParams.targetUsers - Array of target user IDs
   * @param {Array} launchParams.targetGroups - Array of target group/department names
   * @param {string} launchParams.scheduleType - immediate or scheduled
   * @param {string} [launchParams.scheduleDateTime] - Schedule date/time for delayed launch
   * @param {string} [launchParams.description] - Campaign description
   */
  async launchSimulation(launchParams) {
    try {
      const { simulationId, ...bodyParams } = launchParams;
      const response = await api.post(`${this.baseURL}/${simulationId}/launch/`, bodyParams);
      return {
        success: true,
        data: response.data,
        message: 'Phishing simulation launched successfully'
      };
    } catch (error) {
      console.error('Failed to launch phishing simulation:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to launch phishing simulation'
      };
    }
  }

  /**
   * Get predefined prompt templates for phishing generation
   */
  async getPromptTemplates() {
    try {
      const response = await api.get(`${this.baseURL}/templates/`);
      return {
        success: true,
        data: response.data,
        message: 'Prompt templates retrieved successfully'
      };
    } catch (error) {
      // Fallback to default templates if API doesn't exist yet
      const defaultTemplates = [
        {
          id: 'urgent_action',
          name: 'Urgent Action Required',
          description: 'Creates urgency-based phishing emails',
          category: 'urgency',
          preview: 'Account suspension, immediate action required...'
        },
        {
          id: 'it_support',
          name: 'IT Support Request',
          description: 'IT department impersonation emails',
          category: 'authority',
          preview: 'System maintenance, password reset required...'
        },
        {
          id: 'financial_alert',
          name: 'Financial Alert',
          description: 'Banking/financial service emails',
          category: 'financial',
          preview: 'Suspicious activity detected on your account...'
        },
        {
          id: 'hr_notice',
          name: 'HR Notice',
          description: 'Human resources department emails',
          category: 'internal',
          preview: 'Policy update, employee handbook changes...'
        },
        {
          id: 'delivery_notification',
          name: 'Delivery Notification',
          description: 'Package delivery service emails',
          category: 'logistics',
          preview: 'Package delivery failed, reschedule required...'
        }
      ];

      return {
        success: true,
        data: { templates: defaultTemplates },
        message: 'Default prompt templates loaded'
      };
    }
  }

  /**
   * Get simulation statistics and metrics
   */
  async getSimulationMetrics() {
    try {
      const response = await api.get(`${this.baseURL}/metrics/`);
      return {
        success: true,
        data: response.data,
        message: 'Simulation metrics retrieved successfully'
      };
    } catch (error) {
      console.error('Failed to retrieve simulation metrics:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to retrieve simulation metrics'
      };
    }
  }

  /**
   * Edit phishing simulation content without re-running sanitizer
   * @param {string} simulationID - ID of the simulation to edit
   * @param {Object} data - Edit data
   * @param {string} data.subject - New email subject
   * @param {string} data.body - New email body
   * @param {string} [data.note] - Optional edit note
   */
  async editSimulation(simulationID, data) {
    try {
      const response = await api.post(`/api/simulations/${simulationID}/edit/`, data);
      return {
        success: true,
        data: response.data,
        message: response.data.message || 'Simulation edited successfully'
      };
    } catch (error) {
      console.error('Failed to edit simulation:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to edit simulation'
      };
    }
  }

  /**
   * Alias for editSimulation - Edit phishing simulation content without re-running sanitizer
   * @param {string} simulationID - ID of the simulation to edit
   * @param {Object} data - Edit data containing subject, body, and editReason
   */
  async editPhishingSimulation(simulationID, data) {
    return this.editSimulation(simulationID, data);
  }

  /**
   * Get edit history for a simulation
   * @param {string} simulationID - ID of the simulation to get history for
   */
  async getEditHistory(simulationID) {
    try {
      const response = await api.get(`/api/simulations/${simulationID}/edit/history/`);
      return {
        success: true,
        data: response.data,
        message: 'Edit history retrieved successfully'
      };
    } catch (error) {
      console.error('Failed to get edit history:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to get edit history'
      };
    }
  }

  /**
   * Get organization information for auto-filling company details
   */
  async getOrganizationInfo() {
    try {
      const response = await api.get('/api/users/organization/info/');
      return {
        success: true,
        data: response.data,
        message: 'Organization info retrieved successfully'
      };
    } catch (error) {
      console.error('Failed to get organization info:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to get organization info'
      };
    }
  }
}

// Export singleton instance
const phishingService = new PhishingSimulationService();
export default phishingService;