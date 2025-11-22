import React, { useState, useEffect } from 'react';
import { EyeIcon } from '@heroicons/react/24/outline';
import api from '../../../services/apiService';

const UserAnalyticsWidget = ({ data, loading, onViewDetails }) => {
  const [analyticsData, setAnalyticsData] = useState(null);
  const [analyticsLoading, setAnalyticsLoading] = useState(true);
  
  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        setAnalyticsLoading(true);

        // Try organization analytics first (admin-only)
        try {
          const resp = await api.get('/api/analytics/organization-analytics/');
          const response = resp?.data || resp;
          console.log('📊 Analytics API (org) Response:', response);
          setAnalyticsData(response);
        } catch (orgErr) {
          // If org endpoint is forbidden, try user-level activity endpoint
          const status = orgErr?.response?.status;
          if (status === 403) {
            console.warn('Organization analytics forbidden — trying user-level analytics');
            try {
              const userResp = await api.get('/api/analytics/activity/user/');
              const userData = userResp?.data || userResp;
              console.log('📊 Analytics API (user) Response:', userData);
              setAnalyticsData(userData);
            } catch (userErr) {
              console.error('Failed to fetch user-level analytics:', userErr);
              setAnalyticsData(null);
            }
          } else {
            console.error('Failed to fetch organization analytics:', orgErr);
            setAnalyticsData(null);
          }
        }

        // Also attempt to notify backend of a page visit so analytics collection is written/updated
        try {
          await api.post('/api/analytics/activity/track-page-visit/', { page_path: '/admin/user-analytics-widget' });
          console.log('✅ Tracked page visit for UserAnalyticsWidget');
        } catch (trackErr) {
          console.warn('Failed to post page visit track:', trackErr?.response?.status || trackErr);
        }

      } catch (error) {
        console.error('Failed to fetch analytics:', error);
        setAnalyticsData(null);
      } finally {
        setAnalyticsLoading(false);
      }
    };
    
    fetchAnalytics();
  }, []);
  
  const summary = analyticsData?.organization_summary || {
    total_employees: 0,
    active_users: 0,
    avg_total_sessions: 0,
    avg_session_duration: 0,
    avg_quiz_response_time: 0
  };

  if (loading || analyticsLoading) {
    return (
      <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-6 rounded-lg border border-slate-600/20">
        <div className="animate-pulse">
          <div className="h-4 bg-gray-600 rounded w-3/4 mb-4"></div>
          <div className="h-8 bg-gray-600 rounded w-1/2"></div>
        </div>
      </div>
    );
  }

  // Pass full analytics data to modal
  const modalData = analyticsData;

  return (
    <div 
      className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg cursor-pointer hover:from-slate-800 hover:to-slate-900 transition-all duration-200 group border border-slate-600/20"
      onClick={() => onViewDetails && onViewDetails(modalData)}
    >
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-lg font-semibold text-white mb-1">User Analytics</h3>
          <p className="text-gray-300 text-sm">
            Monitor employee engagement and training activity across your organization.
            {onViewDetails && <span className="text-blue-400 ml-1">Click for details →</span>}
          </p>
        </div>
        {onViewDetails && (
          <EyeIcon className="w-5 h-5 text-gray-400 group-hover:text-blue-400 transition-colors" />
        )}
      </div>

      <div className="grid grid-cols-4 gap-6">
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-400">{summary.total_employees || 0}</div>
          <div className="text-xs text-gray-400">Total Employees</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-green-400">{summary.active_users || 0}</div>
          <div className="text-xs text-gray-400">Active Users</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-purple-400">{summary.avg_total_sessions || 0}</div>
          <div className="text-xs text-gray-400">Avg Sessions</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-yellow-400">{analyticsData?.user_activities?.reduce((sum, user) => sum + (user.click_through_rate || 0), 0) || 0}</div>
          <div className="text-xs text-gray-400">Page Visits</div>
        </div>
      </div>
    </div>
  );
};

export default UserAnalyticsWidget;