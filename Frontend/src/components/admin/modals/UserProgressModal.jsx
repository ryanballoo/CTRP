import React, { useState, useMemo, useEffect } from 'react';
import Modal from '../../common/Modal';
import { 
  UserIcon,
  BuildingOfficeIcon,
  ChartBarIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon
} from '@heroicons/react/24/outline';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell } from 'recharts';
import { riskService } from '../../../services/riskService';

const UserProgressModal = ({ isOpen, onClose, data }) => {
  const [activeTab, setActiveTab] = useState('overview');
  const [sortBy, setSortBy] = useState('progress');
  const [sortOrder, setSortOrder] = useState('desc');
  const [filterDepartment, setFilterDepartment] = useState('all');
  const [riskData, setRiskData] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isOpen) {
      fetchRiskData();
    }
  }, [isOpen]);

  const fetchRiskData = async () => {
    try {
      setLoading(true);
      const response = await riskService.getOrganizationRiskOverview();
      console.log('UserProgressModal API Response:', response);
      setRiskData(response);
    } catch (error) {
      console.error('Failed to fetch risk data:', error);
    } finally {
      setLoading(false);
    }
  };

  // Use real API data or fallback to mock data
  const detailedUserData = useMemo(() => {
    if (riskData?.organization_risk_overview?.length) {
      return riskData.organization_risk_overview.map((emp, index) => ({
        id: index + 1,
        name: emp.name || `User ${emp.userID}`,
        department: emp.department || 'N/A',
        progress: Math.floor(Math.random() * 30) + 60, // Mock progress for now
        completedModules: Math.floor(Math.random() * 5) + 15,
        totalModules: 20,
        lastActivity: emp.last_assessment || '2024-09-15',
        riskScore: emp.current_risk_score || 0
      }));
    }
    
    // Fallback mock data
    return [
      { id: 1, name: 'Alice Johnson', department: 'IT', progress: 95, completedModules: 19, totalModules: 20, lastActivity: '2024-09-15', riskScore: 21 },
      { id: 2, name: 'Bob Smith', department: 'HR', progress: 87, completedModules: 17, totalModules: 20, lastActivity: '2024-09-14', riskScore: 32 },
      { id: 3, name: 'Carol Davis', department: 'Finance', progress: 92, completedModules: 18, totalModules: 20, lastActivity: '2024-09-15', riskScore: 28 },
      { id: 4, name: 'David Wilson', department: 'Sales', progress: 76, completedModules: 15, totalModules: 20, lastActivity: '2024-09-13', riskScore: 45 },
      { id: 5, name: 'Eva Brown', department: 'Marketing', progress: 89, completedModules: 18, totalModules: 20, lastActivity: '2024-09-15', riskScore: 29 },
      { id: 6, name: 'Frank Miller', department: 'Operations', progress: 82, completedModules: 16, totalModules: 20, lastActivity: '2024-09-12', riskScore: 37 },
      { id: 7, name: 'Grace Lee', department: 'IT', progress: 94, completedModules: 19, totalModules: 20, lastActivity: '2024-09-15', riskScore: 23 },
      { id: 8, name: 'Henry Kim', department: 'Legal', progress: 88, completedModules: 17, totalModules: 20, lastActivity: '2024-09-14', riskScore: 31 }
    ];
  }, [riskData]);

  // Department summary data
  const departmentSummary = useMemo(() => {
    const summary = {};
    detailedUserData.forEach(user => {
      if (!summary[user.department]) {
        summary[user.department] = { totalUsers: 0, totalProgress: 0, avgRiskScore: 0, totalRiskScore: 0 };
      }
      summary[user.department].totalUsers++;
      summary[user.department].totalProgress += user.progress;
      summary[user.department].totalRiskScore += user.riskScore;
    });

    return Object.entries(summary).map(([dept, stats]) => ({
      department: dept,
      users: stats.totalUsers,
      avgProgress: Math.round(stats.totalProgress / stats.totalUsers),
      avgRiskScore: (stats.totalRiskScore / stats.totalUsers).toFixed(1)
    }));
  }, [detailedUserData]);

  // Progress trend data (mock historical data)
  const progressTrendData = [
    { week: 'Week 1', IT: 45, HR: 42, Finance: 48, Sales: 40, Marketing: 44, Operations: 41, Legal: 46 },
    { week: 'Week 2', IT: 58, HR: 55, Finance: 61, Sales: 52, Marketing: 57, Operations: 54, Legal: 59 },
    { week: 'Week 3', IT: 72, HR: 68, Finance: 75, Sales: 65, Marketing: 71, Operations: 67, Legal: 73 },
    { week: 'Week 4', IT: 85, HR: 80, Finance: 87, Sales: 76, Marketing: 83, Operations: 79, Legal: 85 },
    { week: 'Current', IT: 94, HR: 87, Finance: 92, Sales: 76, Marketing: 89, Operations: 82, Legal: 88 }
  ];

  // Risk distribution data (calculated from actual user data)
  const riskDistribution = useMemo(() => {
    const riskCounts = {
      low: 0,
      medium: 0,
      high: 0,
      critical: 0
    };

    detailedUserData.forEach(user => {
      if (user.riskScore <= 30) riskCounts.low++;
      else if (user.riskScore <= 50) riskCounts.medium++;
      else if (user.riskScore <= 70) riskCounts.high++;
      else riskCounts.critical++;
    });

    const totalUsers = detailedUserData.length;
    const distribution = [];

    if (riskCounts.low > 0) {
      distribution.push({
        range: 'Low (0-30)',
        count: riskCounts.low,
        color: '#10B981',
        percentage: (riskCounts.low / totalUsers) * 100
      });
    }

    if (riskCounts.medium > 0) {
      distribution.push({
        range: 'Medium (30-50)',
        count: riskCounts.medium,
        color: '#F59E0B',
        percentage: (riskCounts.medium / totalUsers) * 100
      });
    }

    if (riskCounts.high > 0) {
      distribution.push({
        range: 'High (50-70)',
        count: riskCounts.high,
        color: '#EF4444',
        percentage: (riskCounts.high / totalUsers) * 100
      });
    }

    if (riskCounts.critical > 0) {
      distribution.push({
        range: 'Critical (70-100)',
        count: riskCounts.critical,
        color: '#DC2626',
        percentage: (riskCounts.critical / totalUsers) * 100
      });
    }

    return distribution;
  }, [detailedUserData]);

  // Filter and sort users
  const filteredAndSortedUsers = useMemo(() => {
    let filtered = detailedUserData;
    
    if (filterDepartment !== 'all') {
      filtered = filtered.filter(user => user.department === filterDepartment);
    }

    return filtered.sort((a, b) => {
      let aValue = a[sortBy];
      let bValue = b[sortBy];
      
      if (sortBy === 'name') {
        aValue = aValue.toLowerCase();
        bValue = bValue.toLowerCase();
      }
      
      if (sortOrder === 'asc') {
        return aValue > bValue ? 1 : -1;
      } else {
        return aValue < bValue ? 1 : -1;
      }
    });
  }, [detailedUserData, filterDepartment, sortBy, sortOrder]);

  const departments = ['all', ...new Set(detailedUserData.map(user => user.department))];

  const tabs = [
    { id: 'overview', name: 'Overview', icon: ChartBarIcon },
    { id: 'users', name: 'User Details', icon: UserIcon },
    { id: 'departments', name: 'Departments', icon: BuildingOfficeIcon },
    { id: 'trends', name: 'Trends', icon: ArrowTrendingUpIcon }
  ];

  const renderOverviewTab = () => (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <UserIcon className="w-5 h-5 text-blue-400" />
            <h4 className="text-sm font-medium text-gray-300">Total Users</h4>
          </div>
          <p className="text-2xl font-bold text-white mt-2">{detailedUserData.length}</p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <ChartBarIcon className="w-5 h-5 text-green-400" />
            <h4 className="text-sm font-medium text-gray-300">Avg Progress</h4>
          </div>
          <p className="text-2xl font-bold text-white mt-2">
            {Math.round(detailedUserData.reduce((sum, user) => sum + user.progress, 0) / detailedUserData.length)}%
          </p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <ArrowTrendingDownIcon className="w-5 h-5 text-red-400" />
            <h4 className="text-sm font-medium text-gray-300">Avg Risk Score</h4>
          </div>
          <p className="text-2xl font-bold text-white mt-2">
            {(detailedUserData.reduce((sum, user) => sum + user.riskScore, 0) / detailedUserData.length).toFixed(1)}
          </p>
        </div>
      </div>

      {/* Risk Distribution Chart */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h4 className="text-lg font-semibold text-white mb-4">Risk Distribution</h4>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={riskDistribution}
                cx="50%"
                cy="50%"
                innerRadius={40}
                outerRadius={80}
                dataKey="count"
                label={({ range, count, percentage }) => `${range}: ${count} (${percentage.toFixed(0)}%)`}
                labelLine={false}
              >
                {riskDistribution.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#1F2937', 
                  border: '1px solid #374151',
                  borderRadius: '6px'
                }}
                labelStyle={{ color: '#F3F4F6' }}
                formatter={(value, name, props) => [
                  `${value} users (${props.payload.percentage.toFixed(0)}%)`, 
                  props.payload.range
                ]}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
        
        {/* Legend */}
        <div className="flex justify-center space-x-6 mt-4">
          {riskDistribution.map((entry, index) => (
            <div key={index} className="flex items-center space-x-2">
              <div 
                className="w-3 h-3 rounded-full"
                style={{ backgroundColor: entry.color }}
              />
              <span className="text-gray-300 text-sm">{entry.range}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  const renderUsersTab = () => (
    <div className="space-y-4">
      {/* Controls */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-2 sm:space-y-0">
        <div className="flex items-center space-x-4">
          <select
            value={filterDepartment}
            onChange={(e) => setFilterDepartment(e.target.value)}
            className="bg-gray-700 border border-gray-600 rounded px-3 py-1 text-white text-sm"
          >
            {departments.map(dept => (
              <option key={dept} value={dept}>
                {dept === 'all' ? 'All Departments' : dept}
              </option>
            ))}
          </select>
        </div>
        
        <div className="flex items-center space-x-2">
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="bg-gray-700 border border-gray-600 rounded px-3 py-1 text-white text-sm"
          >
            <option value="progress">Progress</option>
            <option value="name">Name</option>
            <option value="department">Department</option>
            <option value="riskScore">Risk Score</option>
          </select>
          
          <button
            onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
            className="bg-gray-700 border border-gray-600 rounded px-3 py-1 text-white text-sm hover:bg-gray-600"
          >
            {sortOrder === 'asc' ? '↑' : '↓'}
          </button>
        </div>
      </div>

      {/* Users Table */}
      <div className="bg-gray-800 rounded-lg overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-700">
              <tr>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">User</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Department</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Progress</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Modules</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Risk Score</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Last Activity</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-700">
              {filteredAndSortedUsers.map(user => (
                <tr key={user.id} className="hover:bg-gray-700">
                  <td className="px-4 py-3">
                    <div>
                      <p className="text-white font-medium">{user.name}</p>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-gray-300">{user.department}</td>
                  <td className="px-4 py-3">
                    <div className="flex items-center space-x-2">
                      <div className="bg-gray-700 rounded-full h-2 w-16">
                        <div 
                          className="bg-blue-500 h-2 rounded-full"
                          style={{ width: `${user.progress}%` }}
                        />
                      </div>
                      <span className="text-white text-sm">{user.progress}%</span>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-gray-300">
                    {user.completedModules}/{user.totalModules}
                  </td>
                  <td className="px-4 py-3">
                    <span className={`text-sm ${user.riskScore <= 30 ? 'text-green-400' : user.riskScore <= 50 ? 'text-yellow-400' : 'text-red-400'}`}>
                      {user.riskScore}/100
                    </span>
                  </td>
                  <td className="px-4 py-3 text-gray-300 text-sm">{user.lastActivity}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const renderDepartmentsTab = () => (
    <div className="space-y-6">
      {/* Department Summary Chart */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h4 className="text-lg font-semibold text-white mb-4">Department Progress Comparison</h4>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={departmentSummary}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="department" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                labelStyle={{ color: '#F3F4F6' }}
              />
              <Bar dataKey="avgProgress" fill="#3B82F6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Department Summary Table */}
      <div className="bg-gray-800 rounded-lg overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-700">
          <h4 className="text-lg font-semibold text-white">Department Summary</h4>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-700">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Department</th>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Users</th>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Avg Progress</th>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Avg Risk Score</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-700">
              {departmentSummary.map(dept => (
                <tr key={dept.department} className="hover:bg-gray-700">
                  <td className="px-6 py-4 text-white font-medium">{dept.department}</td>
                  <td className="px-6 py-4 text-gray-300">{dept.users}</td>
                  <td className="px-6 py-4">
                    <div className="flex items-center space-x-2">
                      <div className="bg-gray-700 rounded-full h-2 w-16">
                        <div 
                          className="bg-blue-500 h-2 rounded-full"
                          style={{ width: `${dept.avgProgress}%` }}
                        />
                      </div>
                      <span className="text-white text-sm">{dept.avgProgress}%</span>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`text-sm ${dept.avgRiskScore <= 30 ? 'text-green-400' : dept.avgRiskScore <= 50 ? 'text-yellow-400' : 'text-red-400'}`}>
                      {dept.avgRiskScore}/100
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const renderTrendsTab = () => (
    <div className="space-y-6">
      <div className="bg-gray-800 rounded-lg p-6">
        <h4 className="text-lg font-semibold text-white mb-4">Progress Trends by Department</h4>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={progressTrendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="week" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                labelStyle={{ color: '#F3F4F6' }}
              />
              <Line type="monotone" dataKey="IT" stroke="#3B82F6" strokeWidth={2} />
              <Line type="monotone" dataKey="HR" stroke="#10B981" strokeWidth={2} />
              <Line type="monotone" dataKey="Finance" stroke="#F59E0B" strokeWidth={2} />
              <Line type="monotone" dataKey="Sales" stroke="#EF4444" strokeWidth={2} />
              <Line type="monotone" dataKey="Marketing" stroke="#8B5CF6" strokeWidth={2} />
              <Line type="monotone" dataKey="Operations" stroke="#06B6D4" strokeWidth={2} />
              <Line type="monotone" dataKey="Legal" stroke="#F97316" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Training Performance Analytics"
      size="xl"
    >
      <div className="space-y-6">
        {/* Tab Navigation */}
        <div className="border-b border-gray-700">
          <nav className="flex space-x-8">
            {tabs.map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-2 py-2 px-1 border-b-2 font-medium text-sm transition-colors ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-400'
                    : 'border-transparent text-gray-400 hover:text-gray-300'
                }`}
              >
                <tab.icon className="w-4 h-4" />
                <span>{tab.name}</span>
              </button>
            ))}
          </nav>
        </div>

        {/* Tab Content */}
        <div className="min-h-96">
          {activeTab === 'overview' && renderOverviewTab()}
          {activeTab === 'users' && renderUsersTab()}
          {activeTab === 'departments' && renderDepartmentsTab()}
          {activeTab === 'trends' && renderTrendsTab()}
        </div>
      </div>
    </Modal>
  );
};

export default UserProgressModal;