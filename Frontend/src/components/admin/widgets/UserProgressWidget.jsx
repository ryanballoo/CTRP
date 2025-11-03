import React from 'react';
import { EyeIcon, UserIcon, ClockIcon, CheckCircleIcon } from '@heroicons/react/24/outline';

const UserProgressWidget = ({ data, loading, onViewDetails }) => {
  // Mock data for demonstration - replace with real API data when available
  const totalUsers = data?.organization_risk_overview?.length || 0;
  const overallCompletionRate = 78; // Mock: 78% completion rate
  const activeUsers = 45; // Mock: Users currently engaged
  const completedAllUsers = 35; // Mock: Users who completed all modules
  const inProgressUsers = 10; // Mock: Users with partial completion
  const upcomingDeadlines = 3; // Mock: Modules due this week

  if (loading) {
    return (
      <div className="bg-gray-700 p-6 rounded-lg">
        <h3 className="text-lg font-semibold text-white mb-4">User Progress</h3>
        <div className="animate-pulse">
          <div className="h-20 bg-gray-600 rounded mb-4"></div>
          <div className="space-y-3">
            {[1, 2, 3].map(i => (
              <div key={i} className="h-12 bg-gray-600 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  // Progress ring calculation
  const circumference = 2 * Math.PI * 45;
  const strokeDasharray = circumference;
  const strokeDashoffset = circumference - (overallCompletionRate / 100) * circumference;

  return (
    <div 
      className="bg-gray-700 p-6 rounded-lg cursor-pointer hover:bg-gray-600 transition-colors duration-200 group"
      onClick={() => onViewDetails && onViewDetails(data)}
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-white">User Progress</h3>
        {onViewDetails && (
          <EyeIcon className="w-5 h-5 text-gray-400 group-hover:text-blue-400 transition-colors" />
        )}
      </div>
      
      {/* Overall Completion Rate with Progress Ring */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-4">
          <div className="relative w-20 h-20">
            <svg className="w-20 h-20 transform -rotate-90" viewBox="0 0 100 100">
              <circle
                cx="50"
                cy="50"
                r="45"
                stroke="#374151"
                strokeWidth="8"
                fill="none"
              />
              <circle
                cx="50"
                cy="50"
                r="45"
                stroke="#10B981"
                strokeWidth="8"
                fill="none"
                strokeDasharray={strokeDasharray}
                strokeDashoffset={strokeDashoffset}
                strokeLinecap="round"
                className="transition-all duration-1000 ease-out"
              />
            </svg>
            <div className="absolute inset-0 flex items-center justify-center">
              <span className="text-lg font-bold text-white">{overallCompletionRate}%</span>
            </div>
          </div>
          <div>
            <p className="text-sm text-gray-300">Overall Completion Rate</p>
            <p className="text-xs text-gray-400">Training modules completed organization-wide</p>
          </div>
        </div>
      </div>
      
      {/* Active vs Completed Users */}
      <div className="bg-gray-800 rounded-lg p-4 mb-4">
        <div className="flex items-center space-x-2 mb-3">
          <UserIcon className="w-4 h-4 text-blue-400" />
          <span className="text-sm font-medium text-white">User Status</span>
        </div>
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center space-x-1">
            <div className="w-2 h-2 bg-blue-400 rounded-full"></div>
            <span className="text-blue-400 font-medium">{activeUsers} Active</span>
          </div>
          <div className="flex items-center space-x-1">
            <div className="w-2 h-2 bg-green-400 rounded-full"></div>
            <span className="text-green-400 font-medium">{completedAllUsers} Completed All</span>
          </div>
          <div className="flex items-center space-x-1">
            <div className="w-2 h-2 bg-yellow-400 rounded-full"></div>
            <span className="text-yellow-400 font-medium">{inProgressUsers} In Progress</span>
          </div>
        </div>
      </div>
      
      {/* Upcoming Deadlines */}
      <div className="bg-gray-800 rounded-lg p-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <ClockIcon className="w-4 h-4 text-orange-400" />
            <span className="text-sm font-medium text-white">Upcoming Deadlines</span>
          </div>
          <div className="flex items-center space-x-2">
            <span className="text-lg font-bold text-orange-400">{upcomingDeadlines}</span>
            <span className="text-xs text-gray-400">due this week</span>
          </div>
        </div>
      </div>
      
      {onViewDetails && (
        <p className="text-xs text-blue-400 mt-3 text-center">
          Click for detailed progress analysis →
        </p>
      )}
    </div>
  );
};

export default UserProgressWidget;