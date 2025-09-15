import React, { useState, useEffect } from 'react';
import Modal from '../../common/Modal';
import { 
  ChartBarIcon,
  UsersIcon,
  TrophyIcon
} from '@heroicons/react/24/outline';

const PerformanceModal = ({ isOpen, onClose }) => {
  const [selectedDepartment, setSelectedDepartment] = useState('all');
  const [performanceData, setPerformanceData] = useState([]);

  useEffect(() => {
    if (isOpen) {
      // Mock performance data
      const mockData = {
        all: [
          { department: 'Engineering', score: 92, users: 45, simulations: 12, trend: 'up' },
          { department: 'Finance', score: 87, users: 28, simulations: 8, trend: 'up' },
          { department: 'HR', score: 79, users: 15, simulations: 6, trend: 'down' },
          { department: 'Sales', score: 85, users: 32, simulations: 10, trend: 'up' },
          { department: 'Marketing', score: 81, users: 22, simulations: 7, trend: 'stable' }
        ],
        engineering: [
          { team: 'Frontend Team', score: 95, users: 12, simulations: 4, trend: 'up' },
          { team: 'Backend Team', score: 91, users: 18, simulations: 5, trend: 'up' },
          { team: 'DevOps Team', score: 89, users: 8, simulations: 2, trend: 'stable' },
          { team: 'QA Team', score: 94, users: 7, simulations: 1, trend: 'up' }
        ]
      };
      
      setPerformanceData(mockData[selectedDepartment] || mockData.all);
    }
  }, [isOpen, selectedDepartment]);

  const getTrendIcon = (trend) => {
    switch (trend) {
      case 'up': return '📈';
      case 'down': return '📉';
      default: return '➡️';
    }
  };

  const getScoreColor = (score) => {
    if (score >= 90) return 'text-green-400';
    if (score >= 80) return 'text-yellow-400';
    return 'text-red-400';
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Department Performance Analysis"
      size="xl"
    >
      <div className="space-y-6">
        
        {/* Filter Controls */}
        <div className="flex items-center justify-between">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              View Performance For:
            </label>
            <select
              value={selectedDepartment}
              onChange={(e) => setSelectedDepartment(e.target.value)}
              className="bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="all">All Departments</option>
              <option value="engineering">Engineering Teams</option>
            </select>
          </div>
          
          <div className="text-right">
            <div className="text-2xl font-bold text-white">
              {Math.round(performanceData.reduce((sum, item) => sum + item.score, 0) / performanceData.length)}%
            </div>
            <div className="text-sm text-gray-400">Average Score</div>
          </div>
        </div>

        {/* Performance Table */}
        <div className="bg-gray-700 rounded-lg overflow-hidden">
          <div className="px-6 py-4 bg-gray-800 border-b border-gray-600">
            <h4 className="text-lg font-semibold text-white flex items-center">
              <ChartBarIcon className="w-5 h-5 mr-2" />
              Performance Metrics
            </h4>
          </div>
          
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-800">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    {selectedDepartment === 'all' ? 'Department' : 'Team'}
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Score
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Users
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Simulations
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Trend
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-600">
                {performanceData.map((item, index) => (
                  <tr key={index} className="hover:bg-gray-600 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        <UsersIcon className="w-5 h-5 text-gray-400 mr-3" />
                        <div className="text-sm font-medium text-white">
                          {item.department || item.team}
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className={`text-sm font-semibold ${getScoreColor(item.score)}`}>
                        {item.score}%
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                      {item.users}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                      {item.simulations}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      <span className="inline-flex items-center">
                        <span className="mr-1">{getTrendIcon(item.trend)}</span>
                        <span className="text-gray-300 capitalize">{item.trend}</span>
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Key Insights */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-green-600 bg-opacity-20 border border-green-600 rounded-lg p-4">
            <div className="flex items-center">
              <TrophyIcon className="w-6 h-6 text-green-400 mr-2" />
              <div>
                <div className="text-sm text-green-400 font-medium">Top Performer</div>
                <div className="text-white font-semibold">
                  {performanceData.reduce((best, current) => 
                    current.score > best.score ? current : best, performanceData[0] || {}
                  )?.department || performanceData.reduce((best, current) => 
                    current.score > best.score ? current : best, performanceData[0] || {}
                  )?.team || 'N/A'}
                </div>
              </div>
            </div>
          </div>

          <div className="bg-blue-600 bg-opacity-20 border border-blue-600 rounded-lg p-4">
            <div className="flex items-center">
              <UsersIcon className="w-6 h-6 text-blue-400 mr-2" />
              <div>
                <div className="text-sm text-blue-400 font-medium">Total Users</div>
                <div className="text-white font-semibold">
                  {performanceData.reduce((sum, item) => sum + item.users, 0)}
                </div>
              </div>
            </div>
          </div>

          <div className="bg-purple-600 bg-opacity-20 border border-purple-600 rounded-lg p-4">
            <div className="flex items-center">
              <ChartBarIcon className="w-6 h-6 text-purple-400 mr-2" />
              <div>
                <div className="text-sm text-purple-400 font-medium">Total Simulations</div>
                <div className="text-white font-semibold">
                  {performanceData.reduce((sum, item) => sum + item.simulations, 0)}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex justify-end space-x-4 pt-4 border-t border-gray-700">
          <button
            onClick={onClose}
            className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
          >
            Close
          </button>
          <button
            onClick={() => alert('Export functionality coming soon!')}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors"
          >
            Export Report
          </button>
        </div>

      </div>
    </Modal>
  );
};

export default PerformanceModal;