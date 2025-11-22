import React, { useState, useEffect } from 'react';
import analyticsService from '../../services/analyticsService';

const UserAnalyticsDashboard = () => {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      const data = await analyticsService.getUserAnalytics();
      setAnalytics(data);
    } catch (err) {
      setError('Failed to load analytics data');
      console.error('Analytics error:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-600">{error}</p>
        <button 
          onClick={fetchAnalytics}
          className="mt-2 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
        >
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">Your Activity Analytics</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* Total Sessions */}
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-blue-800 mb-2">Total Sessions</h3>
          <p className="text-3xl font-bold text-blue-600">
            {analytics?.total_sessions || 0}
          </p>
          <p className="text-sm text-blue-600 mt-1">Login sessions</p>
        </div>

        {/* Login Consistency */}
        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-green-800 mb-2">Login Consistency</h3>
          <p className="text-3xl font-bold text-green-600">
            {analytics?.login_consistency || 0}
          </p>
          <p className="text-sm text-green-600 mt-1">This week</p>
        </div>

        {/* Click Through Rate */}
        <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-purple-800 mb-2">Page Visits</h3>
          <p className="text-3xl font-bold text-purple-600">
            {analytics?.click_through_rate || 0}
          </p>
          <p className="text-sm text-purple-600 mt-1">Total clicks</p>
        </div>

        {/* Average Sessions Per Week */}
        <div className="bg-orange-50 border border-orange-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-orange-800 mb-2">Weekly Sessions</h3>
          <p className="text-3xl font-bold text-orange-600">
            {analytics?.avg_sessions_per_week ? analytics.avg_sessions_per_week.toFixed(1) : '0.0'}
          </p>
          <p className="text-sm text-orange-600 mt-1">Average per week</p>
        </div>

        {/* Average Session Duration */}
        <div className="bg-teal-50 border border-teal-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-teal-800 mb-2">Session Duration</h3>
          <p className="text-3xl font-bold text-teal-600">
            {analytics?.avg_session_duration ? analytics.avg_session_duration.toFixed(1) : '0.0'}
          </p>
          <p className="text-sm text-teal-600 mt-1">Minutes average</p>
        </div>

        {/* Average Quiz Response Time */}
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-red-800 mb-2">Quiz Response Time</h3>
          <p className="text-3xl font-bold text-red-600">
            {analytics?.avg_response_time ? analytics.avg_response_time.toFixed(1) : '0.0'}
          </p>
          <p className="text-sm text-red-600 mt-1">Minutes average</p>
        </div>
      </div>

      {/* Last Updated */}
      {analytics?.last_updated && (
        <div className="mt-6 text-sm text-gray-500">
          Last updated: {new Date(analytics.last_updated).toLocaleString()}
        </div>
      )}

      {/* Refresh Button */}
      <div className="mt-4">
        <button 
          onClick={fetchAnalytics}
          className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
        >
          Refresh Analytics
        </button>
      </div>
    </div>
  );
};

export default UserAnalyticsDashboard;