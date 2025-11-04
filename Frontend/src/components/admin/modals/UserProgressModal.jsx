import React, { useState, useMemo, useEffect } from 'react';
import Modal from '../../common/Modal';
import { 
  UserIcon,
  BuildingOfficeIcon,
  ChartBarIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon
} from '@heroicons/react/24/outline';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend, LineChart, Line } from 'recharts';
import { riskService } from '../../../services/riskService';

const UserProgressModal = ({ isOpen, onClose, data }) => {
  const [activeTab, setActiveTab] = useState('overview');
  const [sortBy, setSortBy] = useState('progress');
  const [sortOrder, setSortOrder] = useState('desc');
  const [filterDepartment, setFilterDepartment] = useState('all');
  const [riskData, setRiskData] = useState(null);
  const [, setLoading] = useState(false);
  const [trendPeriod, setTrendPeriod] = useState('6'); // 3, 6, or 12 months
  const [trendFilter, setTrendFilter] = useState('all'); // all or specific department

  useEffect(() => {
    if (isOpen) {
      fetchRiskData();
    }
  }, [isOpen]);

  const fetchRiskData = async () => {
    try {
      setLoading(true);
      const response = await riskService.getOrganizationRiskOverview();

      setRiskData(response);
    } catch (error) {
      console.error('Failed to fetch risk data:', error);
    } finally {
      setLoading(false);
    }
  };

  // Use real API data where available, N/A for unavailable data - EXCLUDE SECURITY ADMIN
  const detailedUserData = useMemo(() => {
    if (riskData?.organization_risk_overview?.length) {
      return riskData.organization_risk_overview
        .filter(emp => emp.role === 'EMPLOYEE' || (!emp.role && emp.userID !== 'admin'))
        .map((emp, index) => ({
          id: index + 1,
          name: emp.name || emp.userID || `User ${index + 1}`,
          department: emp.department || 'N/A',
          progress: 'N/A', // No progress API available
          completedModules: 'N/A', // No module completion API available
          totalModules: 'N/A', // No total modules API available
          lastActivity: emp.last_assessment || 'N/A',
          riskScore: Math.round(emp.current_risk_score || 0)
        }));
    }
    
    // Return empty array if no data
    return [];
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
      avgProgress: 'N/A',
      avgRiskScore: (stats.totalRiskScore / stats.totalUsers).toFixed(1)
    }));
  }, [detailedUserData]);



  // Risk distribution data (calculated from actual user data)
  const riskDistribution = useMemo(() => {
    const riskCounts = {
      low: 0,
      medium: 0,
      high: 0
    };

    detailedUserData.forEach(user => {
      if (user.riskScore <= 30) riskCounts.low++;
      else if (user.riskScore <= 70) riskCounts.medium++;
      else riskCounts.high++;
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
        range: 'Medium (30-70)',
        count: riskCounts.medium,
        color: '#F59E0B',
        percentage: (riskCounts.medium / totalUsers) * 100
      });
    }

    if (riskCounts.high > 0) {
      distribution.push({
        range: 'High (70-100)',
        count: riskCounts.high,
        color: '#EF4444',
        percentage: (riskCounts.high / totalUsers) * 100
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
            N/A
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
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={riskDistribution}
                cx="50%"
                cy="50%"
                innerRadius={30}
                outerRadius={70}
                paddingAngle={2}
                dataKey="count"
              >
                {riskDistribution.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip 
                content={({ active, payload }) => {
                  if (active && payload && payload.length) {
                    const data = payload[0].payload;
                    return (
                      <div className="bg-gray-800 p-3 rounded-lg shadow-lg border border-gray-600">
                        <p className="text-white font-semibold">{data.range}</p>
                        <p className="text-gray-300 text-sm">{data.count} users ({data.percentage.toFixed(0)}%)</p>
                      </div>
                    );
                  }
                  return null;
                }}
              />
              <Legend 
                content={({ payload }) => (
                  <div className="flex justify-center space-x-4 mt-4">
                    {payload.map((entry, index) => (
                      <div key={index} className="flex items-center">
                        <div 
                          className="w-3 h-3 rounded-full mr-2"
                          style={{ backgroundColor: entry.color }}
                        />
                        <span className="text-gray-300 text-xs">{riskDistribution[index]?.range}</span>
                      </div>
                    ))}
                  </div>
                )}
              />
            </PieChart>
          </ResponsiveContainer>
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
                    <span className="text-gray-400 text-sm">N/A</span>
                  </td>
                  <td className="px-4 py-3 text-gray-300">
                    N/A
                  </td>
                  <td className="px-4 py-3">
                    <span className={`text-sm ${user.riskScore <= 30 ? 'text-green-400' : user.riskScore <= 70 ? 'text-yellow-400' : 'text-red-400'}`}>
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
                    <span className="text-gray-400 text-sm">N/A</span>
                  </td>
                  <td className="px-6 py-4">
                    <span className={`text-sm ${dept.avgRiskScore <= 30 ? 'text-green-400' : dept.avgRiskScore <= 70 ? 'text-yellow-400' : 'text-red-400'}`}>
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

  // Module completion trends (mock data based on selected period and filter)
  const moduleCompletionTrends = useMemo(() => {
    const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const periodMonths = parseInt(trendPeriod);
    const currentDate = new Date();
    const months = [];
    
    // Generate actual months going backwards from current month
    for (let i = periodMonths - 1; i >= 0; i--) {
      const date = new Date(currentDate.getFullYear(), currentDate.getMonth() - i, 1);
      months.push(monthNames[date.getMonth()]);
    }
    
    // Mock data based on filter
    const baseCompletions = trendFilter === 'all' ? 25 : 15;
    
    return months.map(month => ({
      month,
      completedModules: Math.floor(Math.random() * 20) + baseCompletions,
      totalModules: 50,
      completionRate: Math.floor(Math.random() * 30) + 60 // 60-90% range
    }));
  }, [trendPeriod, trendFilter]);

  const renderTrendsTab = () => (
    <div className="space-y-6">
      <div className="bg-gray-800 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h4 className="text-lg font-semibold text-white">Module Completion Trends</h4>
          <div className="flex space-x-4">
            {/* Time Period Filter */}
            <div className="flex space-x-2">
              {['3', '6', '12'].map(period => (
                <button
                  key={period}
                  onClick={() => setTrendPeriod(period)}
                  className={`px-3 py-1 text-sm rounded-md transition-colors ${
                    trendPeriod === period
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                  }`}
                >
                  {period} months
                </button>
              ))}
            </div>
            
            {/* Department Filter */}
            <select
              value={trendFilter}
              onChange={(e) => setTrendFilter(e.target.value)}
              className="bg-gray-700 border border-gray-600 rounded px-3 py-1 text-white text-sm"
            >
              <option value="all">All Departments</option>
              {departments.filter(dept => dept !== 'all').map(dept => (
                <option key={dept} value={dept}>{dept}</option>
              ))}
            </select>
          </div>
        </div>
        
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={moduleCompletionTrends}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="month" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                labelStyle={{ color: '#F3F4F6' }}
                formatter={(value, name) => [
                  `${value} modules`,
                  'Completed Modules'
                ]}
              />
              <Line 
                type="monotone" 
                dataKey="completedModules" 
                stroke="#3B82F6" 
                strokeWidth={3}
                dot={{ fill: '#3B82F6', strokeWidth: 2, r: 4 }}
                name="Completed Modules" 
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
        
        {/* Summary Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6">
          <div className="bg-gray-700 rounded-lg p-4">
            <h5 className="text-gray-300 text-sm font-medium mb-2">Total Modules Completed</h5>
            <div className="flex items-center space-x-2">
              <span className="text-2xl font-bold text-blue-400">
                {moduleCompletionTrends.reduce((sum, item) => sum + item.completedModules, 0)}
              </span>
              <span className="text-gray-400 text-sm">in {trendPeriod} months</span>
            </div>
          </div>
          
          <div className="bg-gray-700 rounded-lg p-4">
            <h5 className="text-gray-300 text-sm font-medium mb-2">Average Completion Rate</h5>
            <div className="flex items-center space-x-2">
              <span className="text-2xl font-bold text-green-400">
                {Math.round(moduleCompletionTrends.reduce((sum, item) => sum + item.completionRate, 0) / moduleCompletionTrends.length)}%
              </span>
              <span className="text-gray-400 text-sm">overall</span>
            </div>
          </div>
          
          <div className="bg-gray-700 rounded-lg p-4">
            <h5 className="text-gray-300 text-sm font-medium mb-2">Trend Direction</h5>
            <div className="flex items-center space-x-2">
              <span className="text-2xl font-bold text-yellow-400">📈</span>
              <span className="text-gray-400 text-sm">Improving</span>
            </div>
          </div>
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