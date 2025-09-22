import React from 'react';
import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Cell } from 'recharts';
import { EyeIcon } from '@heroicons/react/24/outline';

const UserProgressWidget = ({ data, loading, onViewDetails }) => {
  // Use passed data or fallback to static data
  const progressData = data?.userProgress?.modules || [
    { name: 'Email Security', completed: 75, color: '#0ea5e9' },
    { name: 'Password Mgmt', completed: 60, color: '#f97316' },
    { name: 'Phishing Awareness', completed: 45, color: '#0ea5e9' },
    { name: 'Data Protection', completed: 30, color: '#f97316' }
  ];

  // Map data to chart format
  const chartData = progressData.map((item, index) => ({
    name: item.name,
    completed: item.completed,
    color: index % 2 === 0 ? '#0ea5e9' : '#f97316'
  }));

  const averageProgress = data?.userProgress?.averageProgress || 
    Math.round(chartData.reduce((sum, item) => sum + item.completed, 0) / chartData.length);

  if (loading) {
    return (
      <div className="bg-gray-700 p-6 rounded-lg">
        <h3 className="text-lg font-semibold text-white mb-4">User Progress</h3>
        <div className="animate-pulse">
          <div className="h-4 bg-gray-600 rounded mb-4"></div>
          <div className="space-y-3">
            {[1, 2, 3, 4].map(i => (
              <div key={i} className="h-8 bg-gray-600 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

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
      <p className="text-gray-300 text-sm mb-6">
        Track the completion of training modules and overall progress of users.
        {onViewDetails && <span className="text-blue-400 ml-1">Click for details →</span>}
      </p>
      
      <div className="h-40">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={progressData}
            layout="horizontal"
            margin={{ top: 5, right: 30, left: 80, bottom: 5 }}
          >
            <XAxis 
              type="number" 
              domain={[0, 100]}
              tick={{ fill: '#d1d5db', fontSize: 12 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis 
              type="category" 
              dataKey="name"
              tick={{ fill: '#d1d5db', fontSize: 12 }}
              axisLine={false}
              tickLine={false}
              width={70}
            />
            <Bar dataKey="completed" radius={[0, 4, 4, 0]}>
              {progressData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      
      {/* Progress Summary */}
      <div className="mt-4 text-sm text-gray-300">
        <div className="flex justify-between">
          <span>Average Progress:</span>
          <span className="text-blue-400 font-semibold">
            {averageProgress}%
          </span>
        </div>
      </div>
    </div>
  );
};

export default UserProgressWidget;