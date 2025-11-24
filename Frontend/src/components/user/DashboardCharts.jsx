import React, { useState, useEffect } from "react";
import {
  PieChart, Pie, Cell,
  BarChart, Bar, XAxis, YAxis, Tooltip,
  LineChart, Line, CartesianGrid
} from "recharts";
import { BookOpenIcon, ChartBarIcon, ClockIcon, EyeIcon } from '@heroicons/react/24/outline';

const COLORS = ["#10B981", "#F59E0B", "#6B7280"];

// Dummy data
const pieData = [
  { name: "Completed", value: 60 },
  { name: "In Progress", value: 25 },
  { name: "Not Started", value: 15 },
];

const barData = [
  { name: "Week 1", completed: 4, pending: 2 },
  { name: "Week 2", completed: 6, pending: 1 },
  { name: "Week 3", completed: 5, pending: 3 },
  { name: "Week 4", completed: 7, pending: 1 },
];

const lineData = [
  { name: "Mon", activity: 20 },
  { name: "Tue", activity: 35 },
  { name: "Wed", activity: 40 },
  { name: "Thu", activity: 30 },
  { name: "Fri", activity: 50 },
];

function DashboardCharts() {
  const [completionRate, setCompletionRate] = useState(0);
  const [isHovered, setIsHovered] = useState({ completion: false, modules: false, activity: false });

  useEffect(() => {
    setCompletionRate(60);
  }, []);

  const handleHover = (widget, state) => {
    setIsHovered(prev => ({ ...prev, [widget]: state }));
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      {/* Completion Rate Widget */}
      <div 
        className={`
          bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20
          transform transition-all duration-300 ease-in-out cursor-pointer
          ${isHovered.completion ? 'scale-105 shadow-2xl' : 'shadow-lg'}
        `}
        onMouseEnter={() => handleHover('completion', true)}
        onMouseLeave={() => handleHover('completion', false)}
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-lg bg-white bg-opacity-20">
              <BookOpenIcon className="w-6 h-6 text-green-200" />
            </div>
            <h4 className="text-lg font-semibold text-white">Completion Rate</h4>
          </div>
          <EyeIcon className="w-5 h-5 text-gray-400" />
        </div>
        
        <div className="flex justify-center mb-4">
          <PieChart width={200} height={200}>
            <Pie
              data={pieData}
              cx={100}
              cy={100}
              labelLine={false}
              outerRadius={80}
              dataKey="value"
            >
              {pieData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index]} />
              ))}
            </Pie>
          </PieChart>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-3">
          <div className="text-3xl font-bold text-white text-center">{completionRate}%</div>
          <div className="text-sm text-gray-300 text-center">Overall Progress</div>
        </div>
      </div>

      {/* Modules Completed Widget */}
      <div 
        className={`
          bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20
          transform transition-all duration-300 ease-in-out cursor-pointer
          ${isHovered.modules ? 'scale-105 shadow-2xl' : 'shadow-lg'}
        `}
        onMouseEnter={() => handleHover('modules', true)}
        onMouseLeave={() => handleHover('modules', false)}
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-lg bg-white bg-opacity-20">
              <ChartBarIcon className="w-6 h-6 text-blue-200" />
            </div>
            <h4 className="text-lg font-semibold text-white">Modules Completed</h4>
          </div>
          <EyeIcon className="w-5 h-5 text-gray-400" />
        </div>
        
        <div className="mb-4">
          <BarChart width={280} height={180} data={barData}>
            <XAxis dataKey="name" stroke="#9CA3AF" fontSize={12} />
            <YAxis stroke="#9CA3AF" fontSize={12} />
            <Tooltip 
              contentStyle={{ 
                backgroundColor: '#374151', 
                border: 'none', 
                borderRadius: '8px',
                color: '#fff'
              }} 
            />
            <Bar dataKey="completed" fill="#2563EB" radius={[4, 4, 0, 0]} />
            <Bar dataKey="pending" fill="#F59E0B" radius={[4, 4, 0, 0]} />
          </BarChart>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-3">
          <div className="flex justify-between text-sm">
            <span className="text-blue-400">Completed: 22</span>
            <span className="text-yellow-400">Pending: 7</span>
          </div>
        </div>
      </div>

      {/* Weekly Activity Widget */}
      <div 
        className={`
          bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20
          transform transition-all duration-300 ease-in-out cursor-pointer
          ${isHovered.activity ? 'scale-105 shadow-2xl' : 'shadow-lg'}
        `}
        onMouseEnter={() => handleHover('activity', true)}
        onMouseLeave={() => handleHover('activity', false)}
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-lg bg-white bg-opacity-20">
              <ClockIcon className="w-6 h-6 text-green-200" />
            </div>
            <h4 className="text-lg font-semibold text-white">Weekly Activity</h4>
          </div>
          <EyeIcon className="w-5 h-5 text-gray-400" />
        </div>
        
        <div className="mb-4">
          <LineChart width={280} height={180} data={lineData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey="name" stroke="#9CA3AF" fontSize={12} />
            <YAxis stroke="#9CA3AF" fontSize={12} />
            <Tooltip 
              contentStyle={{ 
                backgroundColor: '#374151', 
                border: 'none', 
                borderRadius: '8px',
                color: '#fff'
              }} 
            />
            <Line 
              type="monotone" 
              dataKey="activity" 
              stroke="#10B981" 
              strokeWidth={3}
              dot={{ fill: '#10B981', strokeWidth: 2, r: 4 }}
            />
          </LineChart>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-3">
          <div className="text-3xl font-bold text-white text-center">35</div>
          <div className="text-sm text-gray-300 text-center">Avg. Daily Minutes</div>
        </div>
      </div>
    </div>
  );
}

export default DashboardCharts;
