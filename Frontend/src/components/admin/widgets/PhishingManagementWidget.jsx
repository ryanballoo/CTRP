import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import phishingService from '../../../services/phishingService';
import { 
  SparklesIcon, 
  EnvelopeIcon,
  ClockIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  PlusIcon,
  ArrowRightIcon
} from '@heroicons/react/24/outline';

const PhishingManagementWidget = () => {
  const navigate = useNavigate();
  const [phishingData, setPhishingData] = useState({
    total: 0,
    pending: 0,
    approved: 0,
    sent: 0,
    recent: []
  });
  const [isLoading, setIsLoading] = useState(true);
  const [apiHealthy, setApiHealthy] = useState(null);

  useEffect(() => {
    loadPhishingData();
    checkAPIHealth();
  }, []);

  const checkAPIHealth = async () => {
    const result = await phishingService.testConnection();
    setApiHealthy(result.success);
  };

  const loadPhishingData = async () => {
    setIsLoading(true);
    try {
      // Get statistics from the new API endpoint
      const statsResult = await phishingService.getPhishingStatistics();
      
      // Get recent emails for the list
      const emailsResult = await phishingService.getPhishingEmails();
      
      if (statsResult.success && statsResult.statistics) {
        const stats = statsResult.statistics;
        
        // Get recent emails for display
        let recentEmails = [];
        if (emailsResult.success) {
          let emails = [];
          if (emailsResult.data) {
            if (Array.isArray(emailsResult.data)) {
              emails = emailsResult.data;
            } else if (emailsResult.data.phishing_emails) {
              emails = emailsResult.data.phishing_emails;
            } else if (emailsResult.data.results) {
              emails = emailsResult.data.results;
            } else if (emailsResult.data.data && Array.isArray(emailsResult.data.data)) {
              emails = emailsResult.data.data;
            }
          }
          
          if (Array.isArray(emails)) {
            recentEmails = emails.slice(0, 3); // Show 3 most recent
          }
        }
        
        setPhishingData({
          total: stats.total || 0,
          pending: stats.pending_approval || 0,
          approved: stats.approved || 0,
          sent: stats.sent || 0,
          recent: recentEmails
        });
      } else {
        // Fallback to old method if statistics API fails
        const result = await phishingService.getPhishingEmails();
        if (result.success) {
          let emails = [];
          if (result.data) {
            if (Array.isArray(result.data)) {
              emails = result.data;
            } else if (result.data.phishing_emails) {
              emails = result.data.phishing_emails;
            }
          }
          
          if (!Array.isArray(emails)) {
            emails = [];
          }
          
          setPhishingData({
            total: emails.length,
            pending: emails.filter(e => e.status === 'pending_approval').length,
            approved: emails.filter(e => e.status === 'approved').length,
            sent: emails.filter(e => e.status === 'sent').length,
            recent: emails.slice(0, 3)
          });
        } else {
          // Mock data for demonstration
          setPhishingData({
            total: 1,
            pending: 1,
            approved: 0,
            sent: 0,
            recent: [
              {
                simulation_id: 'SIM-PHISH-1760989038',
                subject: 'Urgent: Account Security Update Required',
                status: 'pending_approval',
                created_at: new Date().toISOString(),
                urgency_level: 'LOW'
              }
            ]
          });
        }
      }
    } catch (error) {
      console.error('Failed to load phishing data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'pending_approval':
        return <ClockIcon className="w-4 h-4 text-yellow-400" />;
      case 'approved':
        return <CheckCircleIcon className="w-4 h-4 text-green-400" />;
      case 'sent':
        return <CheckCircleIcon className="w-4 h-4 text-blue-400" />;
      case 'rejected':
        return <ExclamationTriangleIcon className="w-4 h-4 text-red-400" />;
      default:
        return <EnvelopeIcon className="w-4 h-4 text-gray-400" />;
    }
  };

  const getRiskColor = (riskLevel) => {
    switch (riskLevel) {
      case 'LOW': return 'text-green-400';
      case 'MEDIUM': return 'text-yellow-400';
      case 'HIGH': return 'text-red-400';
      default: return 'text-gray-400';
    }
  };

  if (isLoading) {
    return (
      <div className="bg-gray-800 rounded-lg border border-gray-700 p-6">
        <div className="animate-pulse">
          <div className="flex items-center mb-4">
            <div className="w-6 h-6 bg-gray-600 rounded mr-3"></div>
            <div className="h-6 bg-gray-600 rounded w-40"></div>
          </div>
          <div className="space-y-3">
            <div className="h-4 bg-gray-600 rounded w-full"></div>
            <div className="h-4 bg-gray-600 rounded w-3/4"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg hover:from-slate-800 hover:to-slate-900 transition-all duration-200 border border-slate-600/20 overflow-hidden min-w-0">
      {/* Header */}
      <div className="flex items-center justify-between mb-4 min-w-0">
        <div className="flex items-center min-w-0 flex-1 mr-2">
          <SparklesIcon className="w-6 h-6 text-blue-400 mr-3 flex-shrink-0" />
          <h3 className="text-lg font-semibold text-white truncate">AI Phishing Management</h3>
        </div>
        <button
          onClick={() => navigate('/admin/phishing')}
          className="text-blue-400 hover:text-blue-300 transition-colors flex-shrink-0"
        >
          <ArrowRightIcon className="w-5 h-5" />
        </button>
      </div>

      {/* API Status */}
      <div className={`mb-4 p-3 rounded-lg border ${
        apiHealthy === null ? 'border-gray-600 bg-gray-700' :
        apiHealthy ? 'border-green-500 bg-green-500 bg-opacity-10' :
        'border-red-500 bg-red-500 bg-opacity-10'
      }`}>
        <div className="flex items-center text-sm">
          {apiHealthy === null ? (
            <>
              <div className="w-4 h-4 border-2 border-gray-400 border-t-transparent rounded-full animate-spin mr-2"></div>
              <span className="text-gray-400">Checking LLaMA 3 status...</span>
            </>
          ) : apiHealthy ? (
            <>
              <CheckCircleIcon className="w-4 h-4 text-green-400 mr-2" />
              <span className="text-green-400">LLaMA 3 AI Ready</span>
            </>
          ) : (
            <>
              <ExclamationTriangleIcon className="w-4 h-4 text-red-400 mr-2" />
              <span className="text-red-400">AI System Unavailable</span>
            </>
          )}
        </div>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-2 gap-4 mb-4">
        <div className="text-center">
          <div className="text-2xl font-bold text-white">{phishingData.total}</div>
          <div className="text-xs text-gray-400">Total Generated</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-yellow-400">{phishingData.pending}</div>
          <div className="text-xs text-gray-400">Pending Review</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-green-400">{phishingData.approved}</div>
          <div className="text-xs text-gray-400">Approved</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-400">{phishingData.sent}</div>
          <div className="text-xs text-gray-400">Sent</div>
        </div>
      </div>

      {/* Recent Emails */}
      <div className="mb-4">
        <h4 className="text-sm font-medium text-gray-300 mb-2">Recent Generated Emails</h4>
        {phishingData.recent.length === 0 ? (
          <div className="text-center py-4">
            <EnvelopeIcon className="w-8 h-8 text-gray-600 mx-auto mb-2" />
            <p className="text-sm text-gray-400">No emails generated yet</p>
          </div>
        ) : (
          <div className="space-y-2 overflow-hidden">
            {phishingData.recent.map((email) => (
              <div key={email.simulation_id} className="bg-gray-700 rounded p-3 min-w-0">
                <div className="flex items-center justify-between mb-1 min-w-0">
                  <div className="flex items-center min-w-0 flex-1 mr-2">
                    {getStatusIcon(email.status)}
                    <span className="ml-2 text-sm text-white font-medium truncate flex-1">
                      {email.subject || 'Untitled Email'}
                    </span>
                  </div>
                  <span className={`text-xs flex-shrink-0 ${getRiskColor(email.urgency_level)}`}>
                    {email.urgency_level}
                  </span>
                </div>
                <div className="text-xs text-gray-400 truncate">
                  ID: {email.simulation_id.length > 20 ? email.simulation_id.substring(0, 20) + '...' : email.simulation_id} • {new Date(email.created_at).toLocaleDateString()}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Action Buttons */}
      <div className="flex space-x-2">
        <button
          onClick={() => navigate('/admin/phishing')}
          className="flex-1 bg-blue-600 hover:bg-blue-700 text-white text-sm py-2 px-3 rounded font-medium transition-colors flex items-center justify-center"
        >
          <PlusIcon className="w-4 h-4 mr-1" />
          Generate Email
        </button>
        <button
          onClick={() => navigate('/admin/phishing')}
          className="flex-1 bg-gray-700 hover:bg-gray-600 text-gray-300 text-sm py-2 px-3 rounded font-medium transition-colors"
        >
          View All
        </button>
      </div>
    </div>
  );
};

export default PhishingManagementWidget;