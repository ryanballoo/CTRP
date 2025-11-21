import React from 'react';
import { XMarkIcon, ChartBarIcon, ClockIcon, CursorArrowRaysIcon, UserIcon } from '@heroicons/react/24/outline';

const UserAnalyticsModal = ({ isOpen, onClose, data }) => {
  if (!isOpen) return null;

  const summary = data?.organization_summary || {};
  const userAnalytics = data?.user_activities || [];

  const getEngagementColor = (consistency) => {
    if (consistency >= 80) return 'text-green-400';
    if (consistency >= 60) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getEngagementLabel = (consistency) => {
    if (consistency >= 80) return 'High';
    if (consistency >= 60) return 'Medium';
    return 'Low';
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-gray-800 rounded-lg max-w-6xl w-full max-h-[90vh] overflow-hidden">
        <div className="flex items-center justify-between p-6 border-b border-gray-700">
          <div className="flex items-center space-x-3">
            <ChartBarIcon className="h-6 w-6 text-blue-400" />
            <h2 className="text-xl font-semibold text-white">Organization User Analytics</h2>
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-white transition-colors">
            <XMarkIcon className="h-6 w-6" />
          </button>
        </div>

        <div className="p-6 overflow-y-auto max-h-[calc(90vh-120px)]">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-gray-700 rounded-lg p-4">
              <div className="text-2xl font-bold text-blue-400">{summary.total_employees || 0}</div>
              <div className="text-sm text-gray-300">Total Employees</div>
            </div>
            <div className="bg-gray-700 rounded-lg p-4">
              <div className="text-2xl font-bold text-green-400">{summary.active_users || 0}</div>
              <div className="text-sm text-gray-300">Active Users</div>
            </div>
            <div className="bg-gray-700 rounded-lg p-4">
              <div className="text-2xl font-bold text-purple-400">{Math.floor((summary.active_users || 0) * 0.6)}</div>
              <div className="text-sm text-gray-300">High Engagement</div>
            </div>
            <div className="bg-gray-700 rounded-lg p-4">
              <div className="text-2xl font-bold text-yellow-400">{summary.avg_session_duration || 0}m</div>
              <div className="text-sm text-gray-300">Avg Duration</div>
            </div>
          </div>

          <div className="bg-gray-700 rounded-lg overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-600">
              <h3 className="text-lg font-semibold text-white">Employee Analytics Details</h3>
            </div>
            
            {userAnalytics.length === 0 ? (
              <div className="p-6 text-center text-gray-400">
                No analytics data available for employees
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-gray-600">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Employee</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Sessions</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Avg Duration</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Engagement</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Click Rate</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Quiz Time</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-600">
                    {userAnalytics.map((user, index) => (
                      <tr key={user.userID || index} className="hover:bg-gray-600">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <UserIcon className="h-5 w-5 text-gray-400 mr-3" />
                            <div>
                              <div className="text-sm font-medium text-white">
                                {user.userID || 'Unknown User'}
                              </div>
                            </div>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm text-white">{user.total_sessions || 0}</div>
                          <div className="text-xs text-gray-400">
                            {(user.avg_sessions_per_week || 0).toFixed(1)}/week
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <ClockIcon className="h-4 w-4 text-gray-400 mr-2" />
                            <span className="text-sm text-white">
                              {(user.avg_session_duration || 0).toFixed(1)}m
                            </span>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <span className={`text-sm font-medium ${getEngagementColor((user.login_consistency || 0) * 100)}`}>
                              {getEngagementLabel((user.login_consistency || 0) * 100)}
                            </span>
                            <span className="text-xs text-gray-400 ml-2">
                              ({((user.login_consistency || 0) * 100).toFixed(0)}%)
                            </span>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <CursorArrowRaysIcon className="h-4 w-4 text-gray-400 mr-2" />
                            <span className="text-sm text-white">
                              {user.click_through_rate || 0}
                            </span>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm text-white">
                            {(user.avg_response_time || 0).toFixed(1)}m
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

          </div>
        </div>

        <div className="px-6 py-4 border-t border-gray-700 bg-gray-750">
          <div className="flex justify-end">
            <button
              onClick={onClose}
              className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-500 transition-colors"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default UserAnalyticsModal;