import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import { EyeIcon } from '@heroicons/react/24/outline';
import { getEmployeeList } from '../../../services/employeeService';

const RiskScoresWidget = ({ data, loading, onViewDetails }) => {
  const [employeeCount, setEmployeeCount] = useState(0);
  
  useEffect(() => {
    const fetchEmployeeCount = async () => {
      try {
        const response = await getEmployeeList();
        setEmployeeCount(response.data?.data?.employees?.length || 0);
      } catch (error) {
        console.error('Failed to fetch employee count:', error);
        setEmployeeCount(0);
      }
    };
    
    fetchEmployeeCount();
  }, []);
  
  // Use real risk distribution data or fallback to mock data
  const riskScores = data?.riskScores;
  const totalUsers = employeeCount;
  
  const riskData = riskScores ? [
    { 
      name: 'Low Risk', 
      value: riskScores.distribution?.low || 0, 
      color: '#10b981', 
      count: riskScores.distribution?.low_count || ((riskScores.distribution?.low || 0) * totalUsers / 100) 
    },
    { 
      name: 'Medium Risk', 
      value: riskScores.distribution?.medium || 0, 
      color: '#f59e0b', 
      count: riskScores.distribution?.medium_count || ((riskScores.distribution?.medium || 0) * totalUsers / 100) 
    },
    { 
      name: 'High Risk', 
      value: riskScores.distribution?.high || 0, 
      color: '#ef4444', 
      count: riskScores.distribution?.high_count || ((riskScores.distribution?.high || 0) * totalUsers / 100) 
    }
  ] : [
    { name: 'Low Risk', value: 60, color: '#10b981', count: 85 },
    { name: 'Medium Risk', value: 25, color: '#f59e0b', count: 35 },
    { name: 'High Risk', value: 15, color: '#ef4444', count: 22 }
  ];

  // Custom tooltip for the pie chart
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-gray-800 p-3 rounded-lg shadow-lg border border-gray-600">
          <p className="text-white font-semibold">{data.name}</p>
          <p className="text-gray-300 text-sm">{data.count} users ({data.value}%)</p>
        </div>
      );
    }
    return null;
  };

  // Custom legend component
  const CustomLegend = ({ payload }) => {
    return (
      <div className="flex justify-center space-x-4 mt-4">
        {payload.map((entry, index) => (
          <div key={index} className="flex items-center">
            <div 
              className="w-3 h-3 rounded-full mr-2"
              style={{ backgroundColor: entry.color }}
            />
            <span className="text-gray-300 text-xs">{entry.value}</span>
          </div>
        ))}
      </div>
    );
  };

  return (
    <div 
      className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg cursor-pointer hover:from-slate-800 hover:to-slate-900 transition-all duration-200 group border border-slate-600/20"
      onClick={() => onViewDetails && onViewDetails(data)}
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-white">Risk Scores</h3>
        {onViewDetails && (
          <EyeIcon className="w-5 h-5 text-gray-400 group-hover:text-blue-400 transition-colors" />
        )}
      </div>
      <p className="text-gray-300 text-sm mb-6">
        Assess total risk scores and identify high-risk users to take preventive measures.
        {onViewDetails && <span className="text-blue-400 ml-1">Click for details →</span>}
      </p>
      
      {/* Pie Chart */}
      <div className="h-48">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={riskData}
              cx="50%"
              cy="50%"
              innerRadius={30}
              outerRadius={70}
              paddingAngle={2}
              dataKey="value"
            >
              {riskData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
            <Legend content={<CustomLegend />} />
          </PieChart>
        </ResponsiveContainer>
      </div>

      {/* Risk Summary Stats */}
      <div className="mt-4 space-y-2">
        <div className="flex justify-between text-sm">
          <span className="text-gray-300">Total Employees:</span>
          <span className="text-white font-semibold">
            {totalUsers || riskData.reduce((sum, item) => sum + item.count, 0)}
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-300">Overall Risk Score:</span>
          <span className="text-yellow-400 font-semibold">
            {riskScores ? `${riskScores.overallRisk || riskScores.overall_risk_score || 0}/100` : '62/100'}
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-300">Risk Level:</span>
          <span className={`font-semibold ${
            (riskScores?.level || riskScores?.overall_risk_level) === 'High' ? 'text-red-400' : 
            (riskScores?.level || riskScores?.overall_risk_level) === 'Medium' ? 'text-yellow-400' : 
            (riskScores?.level || riskScores?.overall_risk_level) === 'Low' ? 'text-green-400' : 'text-gray-400'
          }`}>
            {riskScores?.level || riskScores?.overall_risk_level || 'Medium'}
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-300">Trend:</span>
          <span className="text-green-400 font-semibold">
            {riskScores?.trend === 'improving' ? '↓ Improving' : '→ Stable'}
          </span>
        </div>
      </div>
    </div>
  );
};

export default RiskScoresWidget;