import React, { useState, useMemo, useEffect } from 'react';
import Modal from '../../common/Modal';
import { 
  UserIcon,
  BuildingOfficeIcon,
  ChartBarIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
  AcademicCapIcon
} from '@heroicons/react/24/outline';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend, LineChart, Line } from 'recharts';
import { riskService } from '../../../services/riskService';
import { analyticsService } from '../../../services/analyticsService';
import { getModules } from '../../../services/trainingModules';
import trainingService from '../../../services/trainingService';
import { clusteringService } from '../../../services/clusteringService';

const UserProgressModal = ({ isOpen, onClose, data, initialTab = 'users' }) => {
  const [activeTab, setActiveTab] = useState(initialTab);
  
  // Update active tab when initialTab changes
  useEffect(() => {
    if (isOpen) {
      setActiveTab(initialTab);
    }
  }, [isOpen, initialTab]);
  const [sortBy, setSortBy] = useState('progress');
  const [sortOrder, setSortOrder] = useState('desc');
  const [filterDepartment, setFilterDepartment] = useState('all');
  const [riskData, setRiskData] = useState(null);
  const [, setLoading] = useState(false);
  const [trendPeriod, setTrendPeriod] = useState('6'); // 3, 6, or 12 months
  const [trendFilter, setTrendFilter] = useState('all'); // all or specific department
  const [assignmentType, setAssignmentType] = useState('all'); // all, department, individual
  const [selectedDepartment, setSelectedDepartment] = useState('');
  const [selectedUsers, setSelectedUsers] = useState([]);
  const [selectedTraining, setSelectedTraining] = useState('');
  const [userSearchTerm, setUserSearchTerm] = useState('');
  const [clusterData, setClusterData] = useState(null);
  const [clusterLoading, setClusterLoading] = useState(false);
  const [clusterSearchTerm, setClusterSearchTerm] = useState('');
  const [clusterSortBy, setClusterSortBy] = useState('name');
  const [clusterSortOrder, setClusterSortOrder] = useState('asc');
  const [clusterFilterDepartment, setClusterFilterDepartment] = useState('all');

  useEffect(() => {
    if (isOpen) {
      fetchRiskData();
      fetchAnalyticsData();
      fetchModulePerformance();
      fetchClusterData();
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

  const [analyticsData, setAnalyticsData] = useState(null);
  const [modulePerformance, setModulePerformance] = useState(null);
  const [selectedModuleId, setSelectedModuleId] = useState(null);
  const [modulePerformanceError, setModulePerformanceError] = useState(null);
  const fetchModulePerformance = async () => {
    try {
      console.log('Fetching module performance data...');
      const resp = await analyticsService.getModulePerformance();
      console.log('Module performance response:', resp);
      console.log('Response type:', typeof resp);
      console.log('Response keys:', resp ? Object.keys(resp) : 'null response');
      
      if (resp && resp.success && resp.modules) {
        setModulePerformance(resp);
        if (resp.modules.length > 0) {
          setSelectedModuleId(resp.modules[0].moduleId);
          console.log('Set selected module ID:', resp.modules[0].moduleId);
        }
        setModulePerformanceError(null);
      } else {
        console.warn('Invalid response format, using mock data:', resp);
        // Create mock data with some sample results
        const mockData = {
          success: true,
          modules: getModules().map(m => ({
            moduleId: m.id,
            moduleTitle: m.title,
            results: [
              {
                userID: 'USR-SAMPLE1',
                userName: 'Sample User 1',
                department: 'IT',
                latestQuiz: { percentage: 85, passed: true, submittedAt: new Date() },
                completed: true
              },
              {
                userID: 'USR-SAMPLE2', 
                userName: 'Sample User 2',
                department: 'Finance',
                latestQuiz: { percentage: 65, passed: false, submittedAt: new Date() },
                completed: false
              }
            ]
          }))
        };
        setModulePerformance(mockData);
        if (mockData.modules.length > 0) {
          setSelectedModuleId(mockData.modules[0].moduleId);
        }
        setModulePerformanceError('Using sample data - API response invalid');
      }
    } catch (err) {
      console.error('Failed to fetch module performance:', err);
      console.error('Error status:', err.response?.status);
      console.error('Error data:', err.response?.data);
      
      // Fallback: Use mock data structure to show the UI works
      const mockData = {
        success: true,
        modules: getModules().map(m => ({
          moduleId: m.id,
          moduleTitle: m.title,
          results: [] // Empty results for now
        }))
      };
      setModulePerformance(mockData);
      if (mockData.modules.length > 0) {
        setSelectedModuleId(mockData.modules[0].moduleId);
      }
      
      // If forbidden, try to fetch self-scoped data and show that instead
      if (err && err.response && err.response.status === 403) {
        setModulePerformanceError('Insufficient permissions — module data requires SECURITYADMIN role.');
      } else {
        const errorMsg = err.response?.data?.error || err.message || 'Unknown error';
        setModulePerformanceError(`API Error: ${errorMsg} (showing fallback data)`);
      }
    }
  };
  const fetchAnalyticsData = async () => {
    try {
      const resp = await analyticsService.getOrganizationAnalytics();
      setAnalyticsData(resp);
    } catch (err) {
      // non-fatal: analytics may require SECURITYADMIN role
      console.warn('Failed to fetch organization analytics for UserProgressModal:', err);
      setAnalyticsData(null);
    }
  };

  const fetchClusterData = async () => {
    try {
      setClusterLoading(true);
      const response = await clusteringService.getOrganizationClusters();
      setClusterData(response);
    } catch (error) {
      console.warn('Failed to fetch cluster data (admin-only):', error);
      setClusterData(null);
    } finally {
      setClusterLoading(false);
    }
  };

  // Calculate progress from quiz data
  const calculateProgressFromQuizzes = (userID) => {
    if (!modulePerformance?.modules) return { progress: 'N/A', completedModules: '0/6' };
    
    const totalModules = 6; // Fixed total modules
    let totalScore = 0;
    let completedCount = 0;
    
    modulePerformance.modules.forEach(module => {
      const userResult = module.results?.find(r => r.userID === userID);
      if (userResult?.latestQuiz?.percentage && userResult.latestQuiz.percentage > 0) {
        totalScore += userResult.latestQuiz.percentage;
        completedCount++;
      }
    });
    
    const avgProgress = completedCount > 0 ? Math.round(totalScore / completedCount) : 0;
    return {
      progress: `${avgProgress}%`,
      completedModules: `${completedCount}/${totalModules}`
    };
  };

  // Use real API data where available, N/A for unavailable data - EXCLUDE SECURITY ADMIN
  const detailedUserData = useMemo(() => {
    if (riskData?.organization_risk_overview?.length) {
      // Build analytics lookup by userID if available
      const analyticsMap = (analyticsData && analyticsData.user_activities)
        ? analyticsData.user_activities.reduce((m, u) => { m[u.userID] = u; return m; }, {})
        : {};

      return riskData.organization_risk_overview
        .filter(emp => emp.role === 'EMPLOYEE' || (!emp.role && emp.userID !== 'admin'))
        .map((emp, index) => {
          const analytics = analyticsMap[emp.userID] || {};

          // Prefer the most recent quiz result date from analytics (`last_quiz_date`),
          // fall back to existing risk `last_assessment` field or 'N/A'.
          let lastActivityRaw = analytics.last_quiz_date || emp.last_assessment || null;
          let lastActivity = 'N/A';

          if (lastActivityRaw) {
            try {
              // Normalize to a readable date string if possible
              const d = new Date(lastActivityRaw);
              if (!isNaN(d.getTime())) {
                lastActivity = d.toLocaleDateString();
              } else {
                lastActivity = String(lastActivityRaw);
              }
            } catch (e) {
              lastActivity = String(lastActivityRaw);
            }
          }

          // Calculate progress from quiz data
          const { progress, completedModules } = calculateProgressFromQuizzes(emp.userID);
          
          // Debug logging
          if (emp.userID === 'USR-FD06FFB1F2F5') {
            console.log(`Debug for ${emp.userID}:`, { progress, completedModules, modulePerformance });
          }

          return {
            id: index + 1,
            userID: emp.userID,
            name: emp.name || emp.userID || `User ${index + 1}`,
            department: emp.department || 'N/A',
            progress,
            completedModules,
            totalModules: 6,
            lastActivity,
            riskScore: emp.current_risk_score || 0
          };
        });
    }
    
    // Return empty array if no data
    return [];
  }, [riskData, modulePerformance]);

  // Department summary data
  const departmentSummary = useMemo(() => {
    const summary = {};
    detailedUserData.forEach(user => {
      if (!summary[user.department]) {
        summary[user.department] = { totalUsers: 0, totalProgress: 0, avgRiskScore: 0, totalRiskScore: 0 };
      }
      summary[user.department].totalUsers++;
      
      // Extract numeric progress value
      const progressNum = parseInt(user.progress.replace('%', '')) || 0;
      summary[user.department].totalProgress += progressNum;
      summary[user.department].totalRiskScore += user.riskScore;
    });

    return Object.entries(summary).map(([dept, stats]) => ({
      department: dept,
      users: stats.totalUsers,
      avgProgress: `${Math.round(stats.totalProgress / stats.totalUsers)}%`,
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
    { id: 'users', name: 'User Details', icon: UserIcon },
    { id: 'quizzes', name: 'Quizzes Completed', icon: ChartBarIcon },
    { id: 'departments', name: 'Departments', icon: BuildingOfficeIcon },
    { id: 'clusters', name: 'Behavioral Clusters', icon: ChartBarIcon },
    { id: 'trends', name: 'Trends', icon: ArrowTrendingUpIcon },
    { id: 'assign', name: 'Assign Training', icon: AcademicCapIcon }
  ];

  const renderOverviewTab = () => (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-slate-800 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <UserIcon className="w-5 h-5 text-blue-400" />
            <h4 className="text-sm font-medium text-gray-300">Total Users</h4>
          </div>
          <p className="text-2xl font-bold text-white mt-2">{detailedUserData.length}</p>
        </div>
        
        <div className="bg-slate-800 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <ChartBarIcon className="w-5 h-5 text-green-400" />
            <h4 className="text-sm font-medium text-gray-300">Avg Progress</h4>
          </div>
          <p className="text-2xl font-bold text-white mt-2">
            N/A
          </p>
        </div>
        
        <div className="bg-slate-800 rounded-lg p-4">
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
      <div className="bg-slate-800 rounded-lg p-6">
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
      <div className="bg-slate-800 rounded-lg overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-slate-700">
              <tr>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">User</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Department</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Progress</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Modules</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Risk Score</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Last Activity</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-600/30">
              {filteredAndSortedUsers.map(user => (
                <tr key={user.id} className="hover:bg-slate-700/50">
                  <td className="px-4 py-3">
                    <div>
                      <p className="text-white font-medium">{user.name}</p>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-gray-300">{user.department}</td>
                  <td className="px-4 py-3">
                    <span className="text-gray-300 text-sm">{user.progress}</span>
                  </td>
                  <td className="px-4 py-3 text-gray-300">
                    {user.completedModules}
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

  const renderTrainingsTab = () => {
    const modules = (modulePerformance && modulePerformance.modules) || getModules().map(m => ({ moduleId: m.id, moduleTitle: m.title, results: [] }));

    if (modulePerformanceError) {
      return (
        <div className="bg-slate-800 rounded-lg p-4">
          <p className="text-yellow-300">{modulePerformanceError}</p>
          <button onClick={fetchModulePerformance} className="mt-3 inline-block bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded">Retry</button>
        </div>
      );
    }

    if (!modules || modules.length === 0) {
      return (
        <div className="bg-slate-800 rounded-lg p-4">
          <p className="text-gray-300">No training module data available.</p>
          <button onClick={fetchModulePerformance} className="mt-3 inline-block bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded">Retry</button>
        </div>
      );
    }

    return (
      <div className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {modules.map(mod => {
            const completedCount = (mod.results || []).filter(r => r.completed).length;
            return (
              <div key={mod.moduleId} className="bg-slate-800 rounded-lg p-4">
                <h4 className="text-white font-medium">{mod.moduleTitle}</h4>
                <p className="text-gray-300 text-sm mt-2">Completed by <strong className="text-white">{completedCount}</strong> users</p>
                <p className="text-gray-400 text-xs mt-1">Module ID: {mod.moduleId}</p>
              </div>
            );
          })}
        </div>
      </div>
    );
  };

  const renderQuizzesTab = () => {
    const modules = (modulePerformance && modulePerformance.modules) || [];
    const selectedModule = modules.find(m => m.moduleId === selectedModuleId) || modules[0] || null;
    if (modulePerformanceError) {
      return (
        <div className="bg-slate-800 rounded-lg p-4">
          <p className="text-yellow-300">{modulePerformanceError}</p>
          <button onClick={fetchModulePerformance} className="mt-3 inline-block bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded">Retry</button>
        </div>
      );
    }

    if (!modules || modules.length === 0) {
      return (
        <div className="bg-slate-800 rounded-lg p-4">
          <p className="text-gray-300">No module performance data available.</p>
          {modulePerformanceError && (
            <p className="text-yellow-400 text-sm mt-2">{modulePerformanceError}</p>
          )}
          <button onClick={fetchModulePerformance} className="mt-3 inline-block bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded">Retry</button>
        </div>
      );
    }

    const selectedResults = (selectedModule && selectedModule.results) || [];

    return (
      <div className="space-y-4">
        <div className="flex space-x-4">
          <div className="w-1/4 bg-slate-800 rounded-lg p-4">
            <h5 className="text-white font-medium mb-3">Modules</h5>
            <div className="space-y-2">
              {(modules.length ? modules : getModules().map(m => ({ moduleId: m.id, moduleTitle: m.title }))).map(mod => (
                <button
                  key={mod.moduleId}
                  onClick={() => setSelectedModuleId(mod.moduleId)}
                  className={`w-full text-left px-3 py-2 rounded ${selectedModuleId === mod.moduleId ? 'bg-blue-600 text-white' : 'text-gray-300 hover:bg-gray-700'}`}
                >
                  {mod.moduleTitle}
                </button>
              ))}
            </div>
          </div>

          <div className="flex-1 bg-slate-800 rounded-lg p-4">
            <h5 className="text-white font-medium mb-4">{selectedModule ? selectedModule.moduleTitle : 'Module'}</h5>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-slate-700">
                  <tr>
                    <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">User</th>
                    <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Department</th>
                    <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Latest Score</th>
                    <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Passed</th>
                    <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Date</th>
                    <th className="px-4 py-3 text-left text-sm font-medium text-gray-300">Training Completed</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-600/30">
                  {selectedResults.map((r) => (
                    <tr key={r.userID} className="hover:bg-slate-700/50">
                      <td className="px-4 py-3"><p className="text-white font-medium">{r.userName}</p></td>
                      <td className="px-4 py-3 text-gray-300">{r.department}</td>
                      <td className="px-4 py-3 text-gray-300">{r.latestQuiz ? `${r.latestQuiz.percentage}%` : 'N/A'}</td>
                      <td className="px-4 py-3 text-gray-300">{r.latestQuiz ? (r.latestQuiz.passed ? 'Yes' : 'No') : 'N/A'}</td>
                      <td className="px-4 py-3 text-gray-300 text-sm">{r.latestQuiz ? new Date(r.latestQuiz.submittedAt).toLocaleDateString() : 'N/A'}</td>
                      <td className="px-4 py-3 text-gray-300">{r.latestQuiz ? 'Yes' : (r.completed ? (r.firstAttemptPassed ? 'Yes (first passed)' : 'Yes (first failed)') : 'No')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderDepartmentsTab = () => (
    <div className="space-y-6">
      {/* Department Summary Chart */}
      <div className="bg-slate-800 rounded-lg p-6">
        <h4 className="text-lg font-semibold text-white mb-4">Department Progress Comparison</h4>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={departmentSummary.map(dept => ({
              ...dept,
              avgProgressNum: parseInt(dept.avgProgress.replace('%', '')) || 0
            }))}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="department" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                labelStyle={{ color: '#F3F4F6' }}
                formatter={(value) => [`${value}%`, 'Avg Progress']}
              />
              <Bar dataKey="avgProgressNum" fill="#3B82F6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Department Summary Table */}
      <div className="bg-slate-800 rounded-lg overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-600/30">
          <h4 className="text-lg font-semibold text-white">Department Summary</h4>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-slate-700">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Department</th>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Users</th>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Avg Progress</th>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Avg Risk Score</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-600/30">
              {departmentSummary.map(dept => (
                <tr key={dept.department} className="hover:bg-slate-700/50">
                  <td className="px-6 py-4 text-white font-medium">{dept.department}</td>
                  <td className="px-6 py-4 text-gray-300">{dept.users}</td>
                  <td className="px-6 py-4">
                    <span className="text-gray-300 text-sm">{dept.avgProgress}</span>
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
          <div className="bg-slate-700 rounded-lg p-4">
            <h5 className="text-gray-300 text-sm font-medium mb-2">Total Modules Completed</h5>
            <div className="flex items-center space-x-2">
              <span className="text-2xl font-bold text-blue-400">
                {moduleCompletionTrends.reduce((sum, item) => sum + item.completedModules, 0)}
              </span>
              <span className="text-gray-400 text-sm">in {trendPeriod} months</span>
            </div>
          </div>
          
          <div className="bg-slate-700 rounded-lg p-4">
            <h5 className="text-gray-300 text-sm font-medium mb-2">Average Completion Rate</h5>
            <div className="flex items-center space-x-2">
              <span className="text-2xl font-bold text-green-400">
                {Math.round(moduleCompletionTrends.reduce((sum, item) => sum + item.completionRate, 0) / moduleCompletionTrends.length)}%
              </span>
              <span className="text-gray-400 text-sm">overall</span>
            </div>
          </div>
          
          <div className="bg-slate-700 rounded-lg p-4">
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

  const renderClustersTab = () => {
    if (clusterLoading) {
      return (
        <div className="bg-slate-800 rounded-lg p-6 text-center">
          <p className="text-gray-300">Loading cluster analysis...</p>
        </div>
      );
    }

    if (!clusterData) {
      return (
        <div className="bg-slate-800 rounded-lg p-6">
          <p className="text-yellow-300">Cluster analysis requires SECURITYADMIN permissions</p>
          <button onClick={fetchClusterData} className="mt-3 bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded">Retry</button>
        </div>
      );
    }

    const clusterColors = {
      0: '#10B981',
      1: '#3B82F6',
      2: '#EF4444',
      3: '#F59E0B',
      4: '#8B5CF6',
      '-1': '#6B7280'
    };

    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-slate-800 rounded-lg p-4">
            <h4 className="text-sm font-medium text-gray-300">Total Users Analyzed</h4>
            <p className="text-2xl font-bold text-white mt-2">{clusterData.total_users}</p>
          </div>
          <div className="bg-slate-800 rounded-lg p-4">
            <h4 className="text-sm font-medium text-gray-300">Cluster Groups</h4>
            <p className="text-2xl font-bold text-white mt-2">{clusterData.cluster_groups?.length || 0}</p>
          </div>
          <div className="bg-slate-800 rounded-lg p-4">
            <h4 className="text-sm font-medium text-gray-300">High Risk Users</h4>
            <p className="text-2xl font-bold text-red-400 mt-2">
              {clusterData.cluster_groups?.find(g => g.cluster_name === 'High Risk')?.count || 0}
            </p>
          </div>
        </div>

        <div className="bg-slate-800 rounded-lg p-6">
          <h4 className="text-lg font-semibold text-white mb-4">Behavioral Cluster Distribution</h4>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={clusterData.cluster_groups?.map(group => ({
                    name: group.cluster_name,
                    value: group.count,
                    color: clusterColors[group.cluster_id] || '#6B7280'
                  })) || []}
                  cx="50%"
                  cy="50%"
                  innerRadius={40}
                  outerRadius={80}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {clusterData.cluster_groups?.map((group, index) => (
                    <Cell key={`cell-${index}`} fill={clusterColors[group.cluster_id] || '#6B7280'} />
                  ))}
                </Pie>
                <Tooltip 
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="bg-gray-800 p-3 rounded-lg shadow-lg border border-gray-600">
                          <p className="text-white font-semibold">{data.name}</p>
                          <p className="text-gray-300 text-sm">{data.value} users</p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Legend 
                  content={({ payload }) => (
                    <div className="flex flex-wrap justify-center gap-4 mt-4">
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
                  )}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Search and Filter Controls */}
        <div className="bg-slate-800 rounded-lg p-4">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <input
                type="text"
                placeholder="Search users by name or department..."
                value={clusterSearchTerm}
                onChange={(e) => setClusterSearchTerm(e.target.value)}
                className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white placeholder-gray-400"
              />
            </div>
            <div className="flex gap-2">
              <select
                value={clusterFilterDepartment}
                onChange={(e) => setClusterFilterDepartment(e.target.value)}
                className="bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white text-sm"
              >
                <option value="all">All Departments</option>
                {[...new Set(clusterData.cluster_groups?.flatMap(g => g.users?.map(u => u.department) || []) || [])].map(dept => (
                  <option key={dept} value={dept}>{dept}</option>
                ))}
              </select>
              <select
                value={clusterSortBy}
                onChange={(e) => setClusterSortBy(e.target.value)}
                className="bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white text-sm"
              >
                <option value="name">Name</option>
                <option value="department">Department</option>
                <option value="confidence">Confidence</option>
              </select>
              <button
                onClick={() => setClusterSortOrder(clusterSortOrder === 'asc' ? 'desc' : 'asc')}
                className="bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white text-sm hover:bg-gray-600"
              >
                {clusterSortOrder === 'asc' ? '↑' : '↓'}
              </button>
            </div>
          </div>
        </div>

        {/* Cluster Details */}
        <div className="space-y-4">
          {clusterData.cluster_groups?.map(group => {
            let filteredUsers = group.users?.filter(user => {
              const matchesSearch = !clusterSearchTerm || 
                user.name.toLowerCase().includes(clusterSearchTerm.toLowerCase()) ||
                user.department.toLowerCase().includes(clusterSearchTerm.toLowerCase());
              const matchesDepartment = clusterFilterDepartment === 'all' || user.department === clusterFilterDepartment;
              return matchesSearch && matchesDepartment;
            }) || [];

            filteredUsers.sort((a, b) => {
              let aValue = a[clusterSortBy];
              let bValue = b[clusterSortBy];
              
              if (clusterSortBy === 'name' || clusterSortBy === 'department') {
                aValue = aValue.toLowerCase();
                bValue = bValue.toLowerCase();
              }
              
              if (clusterSortOrder === 'asc') {
                return aValue > bValue ? 1 : -1;
              } else {
                return aValue < bValue ? 1 : -1;
              }
            });

            if (filteredUsers.length === 0) return null;

            return (
              <div key={group.cluster_id} className="bg-slate-800 rounded-lg p-6">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <div 
                      className="w-4 h-4 rounded-full"
                      style={{ backgroundColor: clusterColors[group.cluster_id] || '#6B7280' }}
                    />
                    <h5 className="text-lg font-semibold text-white">{group.cluster_name}</h5>
                    <span className="bg-gray-700 text-gray-300 px-2 py-1 rounded text-sm">
                      {filteredUsers.length} users
                    </span>
                  </div>
                </div>
                
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-slate-700">
                      <tr>
                        <th className="px-4 py-2 text-left text-sm font-medium text-gray-300">User</th>
                        <th className="px-4 py-2 text-left text-sm font-medium text-gray-300">Department</th>
                        <th className="px-4 py-2 text-left text-sm font-medium text-gray-300">Confidence</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-600/30">
                      {filteredUsers.map(user => (
                        <tr key={user.userID} className="hover:bg-slate-700/50">
                          <td className="px-4 py-2 text-white">{user.name}</td>
                          <td className="px-4 py-2 text-gray-300">{user.department}</td>
                          <td className="px-4 py-2">
                            <span className={`text-sm ${
                              user.confidence >= 0.8 ? 'text-green-400' : 
                              user.confidence >= 0.6 ? 'text-yellow-400' : 'text-red-400'
                            }`}>
                              {(user.confidence * 100).toFixed(0)}%
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  };

  const renderAssignTab = () => {
    const availableTrainings = getModules().map(module => ({
      id: module.id,
      name: module.title
    }));

    const handleUserSelection = (userId) => {
      setSelectedUsers(prev => 
        prev.includes(userId) 
          ? prev.filter(id => id !== userId)
          : [...prev, userId]
      );
    };

    const handleAssignTraining = async () => {
      if (!selectedTraining) {
        alert('Please select a training module');
        return;
      }

      try {
        let userIds = [];
        
        if (assignmentType === 'all') {
          userIds = detailedUserData.map(user => user.userID); // Use actual userID
        } else if (assignmentType === 'department') {
          if (!selectedDepartment) {
            alert('Please select a department');
            return;
          }
          userIds = detailedUserData
            .filter(user => user.department === selectedDepartment)
            .map(user => user.userID);
        } else {
          if (selectedUsers.length === 0) {
            alert('Please select at least one user');
            return;
          }
          userIds = selectedUsers.map(userId => {
            const user = detailedUserData.find(u => u.id === userId);
            return user ? user.userID : userId;
          });
        }

        const moduleTitle = availableTrainings.find(t => t.id === parseInt(selectedTraining))?.name;
        
        // Assign training to each user individually
        const assignments = [];
        for (const userId of userIds) {
          try {
            const result = await trainingService.assignTraining([userId], parseInt(selectedTraining), moduleTitle);
            assignments.push({ userId, success: true, result });
          } catch (error) {
            console.error(`Failed to assign training to ${userId}:`, error);
            assignments.push({ userId, success: false, error: error.message });
          }
        }
        
        const successCount = assignments.filter(a => a.success).length;
        const failCount = assignments.filter(a => !a.success).length;
        
        if (successCount > 0) {
          console.log(`Training "${moduleTitle}" successfully assigned to ${successCount} users!`);
        }
        

        
        // Reset form
        setSelectedTraining('');
        setAssignmentType('all');
        setSelectedDepartment('');
        setSelectedUsers([]);
        
      } catch (error) {
        console.error('Failed to assign training:', error);
        alert('Failed to assign training. Please try again.');
      }
    };

    return (
      <div className="space-y-1">
        {/* Training Selection */}
        <div className="bg-gray-900 rounded-lg p-6 border border-gray-700">
          <h4 className="text-lg font-semibold text-white mb-4">Select Training Module</h4>
          <select
            value={selectedTraining}
            onChange={(e) => setSelectedTraining(e.target.value)}
            className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white"
          >
            <option value="">Choose a training module...</option>
            {availableTrainings.map(training => (
              <option key={training.id} value={training.id}>{training.name}</option>
            ))}
          </select>
        </div>

        {/* Assignment Type Selection */}
        <div className="bg-gray-900 rounded-lg p-6 border border-gray-700">
          <h4 className="text-lg font-semibold text-white mb-4">Assignment Target</h4>
          <div className="space-y-4">
            <div className="flex items-center space-x-3">
              <input
                type="radio"
                id="assign-all"
                name="assignmentType"
                value="all"
                checked={assignmentType === 'all'}
                onChange={(e) => setAssignmentType(e.target.value)}
                className="text-blue-600"
              />
              <label htmlFor="assign-all" className="text-white">All Users ({detailedUserData.length} employees)</label>
            </div>
            
            <div className="flex items-center space-x-3">
              <input
                type="radio"
                id="assign-department"
                name="assignmentType"
                value="department"
                checked={assignmentType === 'department'}
                onChange={(e) => setAssignmentType(e.target.value)}
                className="text-blue-600"
              />
              <label htmlFor="assign-department" className="text-white">Specific Department</label>
            </div>
            
            {assignmentType === 'department' && (
              <div className="ml-6">
                <select
                  value={selectedDepartment}
                  onChange={(e) => setSelectedDepartment(e.target.value)}
                  className="bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white"
                >
                  <option value="">Select department...</option>
                  {departments.filter(dept => dept !== 'all').map(dept => {
                    const deptUserCount = detailedUserData.filter(user => user.department === dept).length;
                    return (
                      <option key={dept} value={dept}>{dept} ({deptUserCount} users)</option>
                    );
                  })}
                </select>
              </div>
            )}
            
            <div className="flex items-center space-x-3">
              <input
                type="radio"
                id="assign-individual"
                name="assignmentType"
                value="individual"
                checked={assignmentType === 'individual'}
                onChange={(e) => setAssignmentType(e.target.value)}
                className="text-blue-600"
              />
              <label htmlFor="assign-individual" className="text-white">Individual Users</label>
            </div>
          </div>
        </div>

        {/* Individual User Selection */}
        {assignmentType === 'individual' && (
          <div className="bg-gray-900 rounded-lg p-6 border border-gray-700">
            <h4 className="text-lg font-semibold text-white mb-4">Select Users ({selectedUsers.length} selected)</h4>
            
            {/* Search Bar */}
            <div className="mb-4">
              <input
                type="text"
                placeholder="Search users by name or department..."
                value={userSearchTerm}
                onChange={(e) => setUserSearchTerm(e.target.value)}
                className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white placeholder-gray-400"
              />
            </div>
            
            <div className="max-h-64 overflow-y-auto">
              <div className="space-y-2">
                {detailedUserData
                  .filter(user => 
                    user.name.toLowerCase().includes(userSearchTerm.toLowerCase()) ||
                    user.department.toLowerCase().includes(userSearchTerm.toLowerCase())
                  )
                  .map(user => (
                    <div key={user.id} className="flex items-center space-x-3 p-2 hover:bg-gray-700 rounded">
                      <input
                        type="checkbox"
                        id={`user-${user.id}`}
                        checked={selectedUsers.includes(user.id)}
                        onChange={() => handleUserSelection(user.id)}
                        className="text-blue-600"
                      />
                      <label htmlFor={`user-${user.id}`} className="text-white flex-1 cursor-pointer">
                        {user.name} - {user.department}
                      </label>
                    </div>
                  ))
                }
              </div>
            </div>
          </div>
        )}

        {/* Assignment Summary & Action */}
        <div className="bg-gray-900 rounded-lg p-6 border border-gray-700">
          <h4 className="text-lg font-semibold text-white mb-4">Assignment Summary</h4>
          <div className="space-y-2 text-gray-300 mb-4">
            <p><strong>Training:</strong> {selectedTraining ? availableTrainings.find(t => t.id === selectedTraining)?.name : 'None selected'}</p>
            <p><strong>Target:</strong> {
              assignmentType === 'all' ? `All users (${detailedUserData.length} employees)` :
              assignmentType === 'department' ? (selectedDepartment ? 
                `${selectedDepartment} department (${detailedUserData.filter(user => user.department === selectedDepartment).length} users)` : 
                'No department selected') :
              `${selectedUsers.length} individual users`
            }</p>
          </div>
          
          <button
            onClick={handleAssignTraining}
            disabled={!selectedTraining || (assignmentType === 'department' && !selectedDepartment) || (assignmentType === 'individual' && selectedUsers.length === 0)}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-medium py-2 px-4 rounded-lg transition-colors"
          >
            Assign Training
          </button>
        </div>
      </div>
    );
  };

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
          {activeTab === 'users' && renderUsersTab()}
          {activeTab === 'quizzes' && renderQuizzesTab()}
          {activeTab === 'departments' && renderDepartmentsTab()}
          {activeTab === 'clusters' && renderClustersTab()}
          {activeTab === 'trends' && renderTrendsTab()}
          {activeTab === 'assign' && renderAssignTab()}
        </div>
      </div>
    </Modal>
  );
};

export default UserProgressModal;