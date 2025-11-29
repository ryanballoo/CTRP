import React, { useState, useEffect } from 'react';
import { EyeIcon, UserIcon, ClockIcon } from '@heroicons/react/24/outline';
import { getEmployeeList } from '../../../services/employeeService';

const UserProgressWidget = ({ data, loading, onViewDetails }) => {
  const [employeeCount, setEmployeeCount] = useState(0);
  
  useEffect(() => {
    const fetchEmployeeCount = async () => {
      try {
        const response = await getEmployeeList();
        console.log('Employee data structure:', response.data.data);
        setEmployeeCount(response.data?.data?.employees?.length || 0);
      } catch (error) {
        console.error('Failed to fetch employee count:', error);
        setEmployeeCount(0);
      }
    };
    
    fetchEmployeeCount();
  }, []);
  
  // Calculate real progress data
  const modulePerformance = data?.modulePerformance;
  const totalModules = 6;
  
  let totalCompletions = 0;
  let usersWithProgress = 0;
  
  if (modulePerformance?.modules) {
    modulePerformance.modules.forEach(module => {
      if (module.results) {
        module.results.forEach(result => {
          if (result.latestQuiz?.percentage > 0) {
            totalCompletions++;
          }
        });
        usersWithProgress = Math.max(usersWithProgress, module.results.length);
      }
    });
  }
  
  const overallCompletionRate = usersWithProgress > 0 ? Math.round((totalCompletions / (usersWithProgress * totalModules)) * 100) : 0;
  const activeUsers = employeeCount;
  const completedAllUsers = modulePerformance?.modules ? 
    modulePerformance.modules[0]?.results?.filter(r => r.completed).length || 0 : 0;
  const inProgressUsers = usersWithProgress - completedAllUsers;
  const upcomingDeadlines = 0; // No deadline tracking available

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
      className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg cursor-pointer hover:from-slate-800 hover:to-slate-900 transition-all duration-200 group border border-slate-600/20"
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
      <div className="bg-gray-800 rounded-lg p-3 mb-4">
        <div className="flex items-center space-x-2 mb-2">
          <UserIcon className="w-4 h-4 text-blue-400" />
          <span className="text-sm font-medium text-white">User Status</span>
        </div>
        <div className="space-y-1">
          <div className="flex items-center justify-between text-xs">
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-blue-400 rounded-full"></div>
              <span className="text-blue-400">Active</span>
            </div>
            <span className="text-blue-400 font-medium">{activeUsers}</span>
          </div>
          <div className="flex items-center justify-between text-xs">
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-green-400 rounded-full"></div>
              <span className="text-green-400">Completed</span>
            </div>
            <span className="text-green-400 font-medium">{completedAllUsers}</span>
          </div>
          <div className="flex items-center justify-between text-xs">
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-yellow-400 rounded-full"></div>
              <span className="text-yellow-400">In Progress</span>
            </div>
            <span className="text-yellow-400 font-medium">{inProgressUsers}</span>
          </div>
        </div>
      </div>
      
      {/* Upcoming Deadlines */}
      <div className="bg-gray-800 rounded-lg p-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <ClockIcon className="w-4 h-4 text-orange-400" />
            <span className="text-sm font-medium text-white">Deadlines</span>
          </div>
          <div className="text-center">
            <div className="text-lg font-bold text-orange-400">{upcomingDeadlines}</div>
            <div className="text-xs text-gray-400">this week</div>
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