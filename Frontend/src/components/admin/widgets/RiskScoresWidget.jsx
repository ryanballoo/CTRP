import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

const RiskScoresWidget = () => {
  // Mock data for risk distribution
  const riskData = [
    { name: 'Low Risk', value: 60, color: '#0ea5e9', count: 85 },
    { name: 'Medium Risk', value: 25, color: '#f97316', count: 35 },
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
    <div className="bg-gray-700 p-6 rounded-lg">
      <h3 className="text-lg font-semibold text-white mb-4">Risk Scores</h3>
      <p className="text-gray-300 text-sm mb-6">
        Assess total risk scores and identify high-risk users to take preventive measures.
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
          <span className="text-gray-300">Total Users:</span>
          <span className="text-white font-semibold">
            {riskData.reduce((sum, item) => sum + item.count, 0)}
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-300">Average Risk Score:</span>
          <span className="text-yellow-400 font-semibold">6.2/10</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-300">Trend:</span>
          <span className="text-green-400 font-semibold">↓ Improving</span>
        </div>
      </div>
    </div>
  );
};

export default RiskScoresWidget;