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
   * Get details of a specific phishing email (alias for getPhishingEmailDetails)
   * @param {string} simulationId - Simulation ID
   */
  async getPhishingEmail(simulationId) {
    return await this.getPhishingEmailDetails(simulationId);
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
   * Launch a phishing simulation to target users/groups (Phase 6 VPS Integration)
   * @param {Object} launchParams - Launch configuration
   * @param {string} launchParams.simulationId - ID of approved phishing email
   * @param {Array} launchParams.targetUsers - Array of target user IDs
   * @param {Array} launchParams.targetGroups - Array of target group/department names
   * @param {string} launchParams.scheduleType - immediate or scheduled
   * @param {string} [launchParams.scheduleDateTime] - Schedule date/time for delayed launch
   * @param {string} [launchParams.description] - Campaign description
   * @param {Array} launchParams.selectedUsersData - Full user data with emails
   * @param {Object} simulationData - Email content data (subject, body)
   */
  async launchSimulation(launchParams, simulationData = null) {
    try {
      // Phase 6: Use new VPS integration endpoint
      if (simulationData && launchParams.selectedUsersData) {
        return await this.sendVPSCampaign(launchParams, simulationData);
      }
      
      // Fallback to old method if no simulation data provided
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
   * Send phishing campaign via Phase 6 VPS Integration
   * @param {Object} launchParams - Launch parameters with user selection
   * @param {Object} simulationData - Email content (subject, body)
   */
  async sendVPSCampaign(launchParams, simulationData) {
    try {
      // Use the simulation data passed in, or fetch it if not provided
      let emailContent = null;
      
      if (simulationData) {
        console.log('� Using provided simulation data:', simulationData);
        
        // Extract email content from the nested structure
        const simData = simulationData.simulation || simulationData;
        console.log('📋 Simulation data:', simData);
        
        const generatedContent = simData.generationData?.generatedContent;
        console.log('🎯 Generated content:', generatedContent);
        
        if (generatedContent) {
          emailContent = {
            subject: generatedContent.subject,
            body: generatedContent.body,
            metadata: generatedContent.metadata
          };
          console.log('✅ Extracted email content from provided data:', emailContent);
        }
      }
      
      // Fallback: fetch email content if not provided or extraction failed
      if (!emailContent && launchParams.simulationId) {
        console.log('🔄 Fetching email content from API...');
        const emailResult = await this.getPhishingEmail(launchParams.simulationId);
        console.log('🔍 Full API Response:', emailResult);
        
        if (emailResult.success) {
          const simData = emailResult.data.simulation || emailResult.data;
          const generatedContent = simData.generationData?.generatedContent;
          
          if (generatedContent) {
            emailContent = {
              subject: generatedContent.subject,
              body: generatedContent.body,
              metadata: generatedContent.metadata
            };
            console.log('✅ Extracted email content from API:', emailContent);
          }
        }
      }

      if (!emailContent || !emailContent.subject || !emailContent.body) {
        throw new Error('Email content (subject and body) is required for VPS campaign');
      }

      // Transform user data to VPS recipient format
      const recipients = launchParams.selectedUsersData.map(user => ({
        email: user.email,
        user_id: user.user_id,
        name: user.full_name || `${user.first_name || ''} ${user.last_name || ''}`.trim(),
        department: user.department || '',
        risk_score: user.risk_score || 0
      }));

      // Determine primary department for campaign
      const departments = [...new Set(recipients.map(r => r.department).filter(Boolean))];
      const primaryDepartment = departments.length === 1 ? departments[0] : 'Mixed';
      
      // Determine risk level based on user risk scores
      const avgRiskScore = recipients.reduce((sum, r) => sum + (r.risk_score || 0), 0) / recipients.length;
      const riskLevel = avgRiskScore >= 70 ? 'high' : avgRiskScore >= 40 ? 'medium' : 'low';

      // Prepare VPS campaign payload
      const campaignPayload = {
        campaign_name: launchParams.description || `Phishing Campaign ${new Date().toLocaleDateString()}`,
        subject: emailContent.subject,
        body: emailContent.body,
        recipients: recipients,
        department: primaryDepartment,
        risk_level: riskLevel,
        simulation_id: launchParams.simulationId,
        created_by: 'admin', // Could be dynamic based on current user
        organization_id: 'default' // Could be dynamic based on organization
      };

      // Send to VPS endpoint
      const response = await api.post('/api/simulations/send/', campaignPayload);
      
      return {
        success: true,
        data: response.data,
        message: `Campaign sent successfully to ${recipients.length} recipients`,
        vps_campaign_id: response.data.campaign_id,
        vps_request_id: response.data.request_id,
        recipients_sent: response.data.sent_count || recipients.length,
        analytics: response.data.analytics || {}
      };
      
    } catch (error) {
      console.error('Failed to send VPS campaign:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to send campaign via VPS'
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

  /**
   * Delete a phishing simulation (admin only)
   * @param {string} simulationId - ID of the simulation to delete
   */
  async deleteSimulation(simulationId) {
    try {
      const response = await api.delete(`/api/simulations/${simulationId}/delete/`);
      return {
        success: true,
        data: response.data,
        message: response.data?.message || 'Simulation deleted successfully'
      };
    } catch (error) {
      console.error('Failed to delete simulation:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: error.response?.data?.message || 'Failed to delete simulation'
      };
    }
  }

  /**
   * Mark a phishing simulation as 'Sent' (admin only)
   * Called after a simulation campaign has been successfully dispatched
   * @param {string} simulationId - ID of the simulation to mark as sent
   */
  async markSimulationSent(simulationId) {
    try {
      const response = await api.post(`/api/simulations/${simulationId}/mark-sent/`);
      return {
        success: true,
        data: response.data,
        message: response.data?.message || 'Simulation marked as sent successfully',
        simulation_id: response.data?.simulation_id,
        sent_at: response.data?.sent_at,
        sent_by: response.data?.sent_by
      };
    } catch (error) {
      console.error('Failed to mark simulation as sent:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: error.response?.data?.message || 'Failed to mark simulation as sent'
      };
    }
  }

  /**
   * Get phishing email statistics
   */
  async getPhishingStatistics() {
    try {
      const response = await api.get(`${this.baseURL}/statistics/`);
      return {
        success: true,
        data: response.data,
        statistics: response.data?.statistics,
        message: 'Statistics retrieved successfully'
      };
    } catch (error) {
      console.error('Failed to get phishing statistics:', error);
      return {
        success: false,
        error: error.response?.data || error.message,
        message: 'Failed to retrieve statistics'
      };
    }
  }
}

// Export singleton instance
const phishingService = new PhishingSimulationService();
export default phishingService;