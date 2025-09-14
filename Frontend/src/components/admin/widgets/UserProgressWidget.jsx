import React from 'react';
import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Cell } from 'recharts';

const UserProgressWidget = () => {
  // Mock data matching your design
  const progressData = [
    { name: 'Email Security', completed: 75, color: '#0ea5e9' },
    { name: 'Password Mgmt', completed: 60, color: '#f97316' },
    { name: 'Phishing Awareness', completed: 45, color: '#0ea5e9' },
    { name: 'Data Protection', completed: 30, color: '#f97316' }
  ];

  return (
    <div className="bg-gray-700 p-6 rounded-lg">
      <h3 className="text-lg font-semibold text-white mb-4">User Progress</h3>
      <p className="text-gray-300 text-sm mb-6">
        Track the completion of training modules and overall progress of users.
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
            {Math.round(progressData.reduce((sum, item) => sum + item.completed, 0) / progressData.length)}%
          </span>
        </div>
      </div>
    </div>
  );
};

export default UserProgressWidget;