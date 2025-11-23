import React from 'react';
import { XMarkIcon, ChartBarIcon, ClockIcon, UserIcon } from '@heroicons/react/24/outline';

const UserAnalyticsModal = ({ isOpen, onClose, data }) => {
  if (!isOpen) return null;

  console.log('UserAnalyticsModal received data:', data);

  const summary = data?.organization_summary || {
    total_employees: 0,
    active_users: 0,
    avg_total_sessions: 0,
    avg_session_duration: 0,
    avg_quiz_response_time: 0
  };
  const userActivities = data?.user_activities || [];
  
  console.log('Summary:', summary);
  console.log('User Activities:', userActivities);
  
  // Debug quiz dates
  userActivities.forEach(user => {
    console.log(`User ${user.userName}: last_quiz_date=${user.last_quiz_date}, last_login=${user.last_login}`);
  });

  const formatDuration = (minutes) => {
    if (!minutes) return '0m';
    return minutes < 60 ? `${minutes.toFixed(1)}m` : `${(minutes/60).toFixed(1)}h`;
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Never';
    return new Date(dateString).toLocaleDateString();
  };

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
      <div className="bg-gradient-to-r from-slate-900 to-slate-950 rounded-lg max-w-6xl w-full max-h-[90vh] overflow-hidden border border-slate-600/20">
        <div className="flex items-center justify-between p-6 border-b border-slate-600/30">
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
            <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg p-4 border border-slate-600/20">
              <div className="text-2xl font-bold text-blue-400">{summary.total_employees || 0}</div>
              <div className="text-sm text-gray-300">Total Employees</div>
            </div>
            <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg p-4 border border-slate-600/20">
              <div className="text-2xl font-bold text-green-400">{summary.active_users || 0}</div>
              <div className="text-sm text-gray-300">Active Users</div>
            </div>
            <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg p-4 border border-slate-600/20">
              <div className="text-2xl font-bold text-purple-400">{summary.avg_total_sessions || 0}</div>
              <div className="text-sm text-gray-300">Avg Sessions</div>
            </div>
            <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg p-4 border border-slate-600/20">
              <div className="text-2xl font-bold text-yellow-400">
                {userActivities.reduce((sum, user) => sum + (user.click_through_rate || 0), 0)}
              </div>
              <div className="text-sm text-gray-300">Total Page Visits</div>
            </div>
          </div>

          <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg overflow-hidden border border-slate-600/20">
            <div className="px-6 py-4 border-b border-slate-600/30">
              <h3 className="text-lg font-semibold text-white">Employee Analytics Details</h3>
            </div>
            
            {userActivities.length === 0 ? (
              <div className="p-6 text-center text-gray-400">
                No analytics data available for employees
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-slate-700">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Employee</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Sessions</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Total Time</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Avg Duration</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Page Visits</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Modules</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Last Activity</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-600/30">
                    {userActivities.map((user, index) => (
                      <tr key={user.userID || index} className="hover:bg-slate-700/50">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <UserIcon className="h-5 w-5 text-gray-400 mr-3" />
                            <div>
                              <div className="text-sm font-medium text-white">
                                {user.userName || 'Unknown User'}
                              </div>
                              <div className="text-xs text-gray-400">
                                {user.userID}
                              </div>
                            </div>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-lg font-bold text-blue-400">{user.total_sessions || 0}</div>
                          <div className="text-xs text-gray-400">
                            {(user.avg_sessions_per_week || 0).toFixed(1)}/week
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm font-semibold text-green-400">
                            {formatDuration(user.total_session_duration)}
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="flex items-center">
                            <ClockIcon className="h-4 w-4 text-gray-400 mr-2" />
                            <span className="text-sm text-white">
                              {formatDuration(user.avg_session_duration)}
                            </span>
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm font-semibold text-purple-400">
                            {user.click_through_rate || 0}
                          </div>
                          <div className="text-xs text-gray-400">
                            {user.page_visits?.length || 0} pages
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm font-semibold text-orange-400">
                            {user.quizzes_passed || 0}/{user.total_quizzes || 6}
                          </div>
                          <div className="text-xs text-gray-400">
                            {user.progress_percent || 0}% complete
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm text-white">
                            {user.last_quiz_date ? formatDate(user.last_quiz_date) : formatDate(user.last_login)}
                          </div>
                          <div className={`text-xs ${
                            user.login_consistency === 1 ? 'text-green-400' : 
                            user.login_consistency > 0.5 ? 'text-yellow-400' : 'text-red-400'
                          }`}>
                            {user.last_quiz_date ? 'Quiz Completed' : 
                             user.login_consistency === 1 ? 'Active' : 
                             user.login_consistency > 0.5 ? 'Regular' : 'Inactive'}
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

        <div className="px-6 py-4 border-t border-slate-600/30 bg-gradient-to-r from-slate-800 to-slate-900">
          <div className="flex justify-end">
            <button
              onClick={onClose}
              className="px-4 py-2 bg-slate-600 text-white rounded-lg hover:bg-slate-500 transition-colors"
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