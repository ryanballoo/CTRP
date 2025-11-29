import React, { useState, useEffect, useMemo, useCallback } from 'react';
import Modal from '../../common/Modal';
import { 
  UserGroupIcon,
  BuildingOfficeIcon,
  ChartBarIcon,
  EyeIcon,
  CursorArrowRaysIcon,
  ArrowPathIcon
} from '@heroicons/react/24/outline';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer, 
  LineChart, 
  Line, 
  PieChart, 
  Pie, 
  Cell
} from 'recharts';
import employeeAnalyticsService from '../../../services/employeeAnalyticsService';

const SimulationAnalyticsModal = ({ isOpen, onClose, data }) => {
  const [activeTab, setActiveTab] = useState('overview');
  const [analyticsData, setAnalyticsData] = useState(null);
  const [highRiskEmployees, setHighRiskEmployees] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedDepartment, setSelectedDepartment] = useState('all');
  const [refreshing, setRefreshing] = useState(false);

  // Monitor analyticsData state changes
  useEffect(() => {
    console.log('📊 [SimulationAnalyticsModal] analyticsData state changed:', analyticsData);
    console.log('📊 [SimulationAnalyticsModal] analyticsData type:', typeof analyticsData);
    if (analyticsData) {
      console.log('📊 [SimulationAnalyticsModal] analyticsData keys:', Object.keys(analyticsData));
      console.log('📊 [SimulationAnalyticsModal] department_analytics exists:', !!analyticsData.department_analytics);
      console.log('📊 [SimulationAnalyticsModal] department_analytics count:', analyticsData.department_analytics?.length);
    }
  }, [analyticsData]);

  useEffect(() => {
    console.log('🔄 [SimulationAnalyticsModal] Modal state changed - isOpen:', isOpen);
    if (isOpen) {
      console.log('🚀 [SimulationAnalyticsModal] Modal opened, fetching data...');
      // Reset states when modal opens
      setAnalyticsData(null);
      setHighRiskEmployees([]);
      fetchAnalyticsData();
    } else {
      console.log('❌ [SimulationAnalyticsModal] Modal closed');
    }
  }, [isOpen]); // eslint-disable-line react-hooks/exhaustive-deps

  const fetchAnalyticsData = useCallback(async () => {
    try {
      setLoading(true);
      console.log('🔍 [SimulationAnalyticsModal] Starting fetchAnalyticsData...');
      console.log('🔍 [SimulationAnalyticsModal] Modal isOpen state:', isOpen);
      
      // Fetch comprehensive analytics data
      console.log('📡 [SimulationAnalyticsModal] Calling API endpoints...');
      
      // Fetch organization analytics first
      console.log('🔄 [SimulationAnalyticsModal] Fetching organization analytics...');
      const orgAnalytics = await employeeAnalyticsService.getOrganizationAnalytics();
      
      // Fetch high-risk employees (handle errors separately)
      let highRisk = [];
      try {
        console.log('🔄 [SimulationAnalyticsModal] Fetching high-risk employees...');
        highRisk = await employeeAnalyticsService.getHighRiskEmployees(10);
      } catch (highRiskError) {
        console.warn('🔶 [SimulationAnalyticsModal] High-risk employees API failed, continuing without it:', highRiskError.message);
        highRisk = []; // Continue with empty high-risk list
      }
      
      console.log('📊 [SimulationAnalyticsModal] API responses received:', { 
        orgAnalyticsType: typeof orgAnalytics, 
        highRiskType: typeof highRisk,
        orgAnalyticsKeys: orgAnalytics ? Object.keys(orgAnalytics) : 'null'
      });
      console.log('🔍 [SimulationAnalyticsModal] Full orgAnalytics response:', orgAnalytics);
      
      if (orgAnalytics && orgAnalytics.department_analytics) {
        console.log('🎯 [SimulationAnalyticsModal] Department analytics found:', orgAnalytics.department_analytics.length, 'departments');
      }

      // Check if modal is still open before processing data
      if (!isOpen) {
        console.log('⚠️ [SimulationAnalyticsModal] Modal closed during API call, ignoring data');
        return;
      }

      // Handle both old axios response format and new direct data format
      let analyticsData = orgAnalytics;
      
      // If it's an axios response object, extract the data
      if (orgAnalytics && orgAnalytics.data && orgAnalytics.status === 200) {
        console.log('🔧 [SimulationAnalyticsModal] Detected axios response format, extracting data');
        analyticsData = orgAnalytics.data;
      }
      
      console.log('🔍 [SimulationAnalyticsModal] Processing analytics data:', {
        dataType: typeof analyticsData,
        hasData: !!analyticsData,
        hasDepartmentAnalytics: !!analyticsData?.department_analytics,
        departmentCount: analyticsData?.department_analytics?.length
      });

      if (analyticsData && analyticsData.department_analytics && Array.isArray(analyticsData.department_analytics)) {
        console.log('✅ [SimulationAnalyticsModal] Valid analytics data received, setting state...');
        console.log('✅ [SimulationAnalyticsModal] Data structure:', {
          organizationExists: !!analyticsData.organization,
          campaignStatsExists: !!analyticsData.email_campaign_stats,
          departmentCount: analyticsData.department_analytics.length
        });
        setAnalyticsData(analyticsData);
        console.log('🎯 [SimulationAnalyticsModal] Analytics data SET successfully');
      } else {
        console.error('❌ [SimulationAnalyticsModal] Missing or invalid department_analytics:', {
          hasDeptAnalytics: !!analyticsData?.department_analytics,
          isArray: Array.isArray(analyticsData?.department_analytics),
          deptData: analyticsData?.department_analytics,
          fullData: analyticsData
        });
        setAnalyticsData(null);
      }

      if (!isOpen) {
        console.log('⚠️ [SimulationAnalyticsModal] Modal closed during high-risk API call, ignoring data');
        return;
      }

      if (highRisk && Array.isArray(highRisk)) {
        console.log('✅ [SimulationAnalyticsModal] Setting high-risk employees:', highRisk.length, 'employees');
        setHighRiskEmployees(highRisk);
      } else if (highRisk && highRisk.employees) {
        console.log('✅ [SimulationAnalyticsModal] Setting high-risk employees from nested:', highRisk.employees.length, 'employees');
        setHighRiskEmployees(highRisk.employees);
      } else {
        console.log('🔶 [SimulationAnalyticsModal] No high-risk employees or unexpected format:', typeof highRisk, highRisk);
        setHighRiskEmployees([]);
      }
    } catch (error) {
      console.error('❌ [SimulationAnalyticsModal] Error fetching organization analytics:', error);
      // Main analytics failed - reset everything
      setAnalyticsData(null);
      setHighRiskEmployees([]);
    } finally {
      setLoading(false);
    }
  }, [isOpen]);

  const handleRefresh = async () => {
    setRefreshing(true);
    await fetchAnalyticsData();
    setRefreshing(false);
  };

  // Memoized chart data
  const chartData = useMemo(() => {
    console.log('🔧 [SimulationAnalyticsModal] Calculating chartData with:', { 
      hasAnalyticsData: !!analyticsData, 
      hasDepartmentAnalytics: !!analyticsData?.department_analytics,
      departmentCount: analyticsData?.department_analytics?.length,
      analyticsDataType: typeof analyticsData,
      analyticsDataKeys: analyticsData ? Object.keys(analyticsData) : 'null'
    });
    
    if (!analyticsData) {
      console.log('❌ [SimulationAnalyticsModal] No analyticsData - returning empty object');
      return {};
    }
    
    if (!analyticsData.department_analytics) {
      console.log('❌ [SimulationAnalyticsModal] No department_analytics - returning empty object');
      return {};
    }
    
    console.log('✅ [SimulationAnalyticsModal] Both analyticsData and department_analytics exist, proceeding with calculations');

    // Group user data by department
    const departmentMap = new Map();
    
    analyticsData.department_analytics.forEach(user => {
      const deptName = user.department || user.employee_department || 'Unknown Department';
      
      if (!departmentMap.has(deptName)) {
        departmentMap.set(deptName, {
          name: deptName,
          employees: 0,
          totalOpenRate: 0,
          totalClickRate: 0,
          userCount: 0
        });
      }
      
      const dept = departmentMap.get(deptName);
      dept.employees += 1;
      dept.totalOpenRate += (user.open_rate || 0);
      dept.totalClickRate += (user.click_rate || 0);
      dept.userCount += 1;
    });
    
    // Convert to chart data with averages
    const departmentChartData = Array.from(departmentMap.values()).map(dept => ({
      name: dept.name,
      employees: dept.employees,
      openRate: dept.userCount > 0 ? ((dept.totalOpenRate / dept.userCount) * 100).toFixed(1) : '0.0',
      clickRate: dept.userCount > 0 ? ((dept.totalClickRate / dept.userCount) * 100).toFixed(1) : '0.0',
      riskScore: dept.userCount > 0 ? (((dept.totalOpenRate + dept.totalClickRate) / dept.userCount) * 50).toFixed(1) : '0.0'
    }));

    const riskDistribution = [
      { name: 'Low Risk', value: 0, color: '#10b981' },
      { name: 'Medium Risk', value: 0, color: '#f59e0b' },
      { name: 'High Risk', value: 0, color: '#f97316' },
      { name: 'Critical Risk', value: 0, color: '#ef4444' }
    ];

    // Calculate risk distribution
    analyticsData.department_analytics.forEach(dept => {
      const riskScore = (dept.open_rate + dept.click_rate) / 2;
      if (riskScore > 0.7) riskDistribution[3].value += dept.employee_count;
      else if (riskScore > 0.5) riskDistribution[2].value += dept.employee_count;
      else if (riskScore > 0.3) riskDistribution[1].value += dept.employee_count;
      else riskDistribution[0].value += dept.employee_count;
    });

    const timelineData = Array.from({ length: 7 }, (_, i) => ({
      day: `Day ${i + 1}`,
      opens: Math.floor(Math.random() * 20) + 10,
      clicks: Math.floor(Math.random() * 8) + 2,
      submissions: Math.floor(Math.random() * 3)
    }));

    const result = {
      departmentData: departmentChartData,
      riskDistribution: riskDistribution.filter(item => item.value > 0),
      timelineData
    };
    
    console.log('📊 [SimulationAnalyticsModal] Calculated chartData:', result);
    return result;
  }, [analyticsData]);

  const filteredDepartmentData = useMemo(() => {
    if (!chartData.departmentData) return [];
    
    if (selectedDepartment === 'all') {
      return chartData.departmentData;
    }
    
    return chartData.departmentData.filter(dept => dept.name === selectedDepartment);
  }, [chartData.departmentData, selectedDepartment]);

  const renderOverviewTab = () => (
    <div className="space-y-6">
      {/* Key Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-gray-600 p-4 rounded-lg">
          <div className="flex items-center">
            <UserGroupIcon className="w-8 h-8 text-blue-400 mr-3" />
            <div>
              <p className="text-2xl font-bold text-white">{analyticsData?.organization?.total_employees || 0}</p>
              <p className="text-gray-300 text-sm">Total Employees</p>
            </div>
          </div>
        </div>
        
        <div className="bg-gray-600 p-4 rounded-lg">
          <div className="flex items-center">
            <ChartBarIcon className="w-8 h-8 text-green-400 mr-3" />
            <div>
              <p className="text-2xl font-bold text-white">{analyticsData?.email_campaign_stats?.total_emails_sent || 0}</p>
              <p className="text-gray-300 text-sm">Active Campaigns</p>
            </div>
          </div>
        </div>
        
        <div className="bg-gray-600 p-4 rounded-lg">
          <div className="flex items-center">
            <EyeIcon className="w-8 h-8 text-yellow-400 mr-3" />
            <div>
              <p className="text-2xl font-bold text-white">
                {analyticsData?.email_campaign_stats?.open_rate || 0}%
              </p>
              <p className="text-gray-300 text-sm">Avg Open Rate</p>
            </div>
          </div>
        </div>
        
        <div className="bg-gray-600 p-4 rounded-lg">
          <div className="flex items-center">
            <CursorArrowRaysIcon className="w-8 h-8 text-red-400 mr-3" />
            <div>
              <p className="text-2xl font-bold text-white">
                {analyticsData?.email_campaign_stats?.click_rate || 0}%
              </p>
              <p className="text-gray-300 text-sm">Avg Click Rate</p>
            </div>
          </div>
        </div>
      </div>

      {/* Department Performance Chart */}
      <div className="bg-gray-600 p-6 rounded-lg" style={{minHeight: '400px'}}>
        <div className="flex items-center justify-between mb-4">
          <h4 className="text-lg font-semibold text-white">Department Performance</h4>
          <select
            value={selectedDepartment}
            onChange={(e) => setSelectedDepartment(e.target.value)}
            className="bg-gray-700 text-white px-3 py-2 rounded border border-gray-500"
          >
            <option value="all">All Departments</option>
            {chartData?.departmentData?.map(dept => (
              <option key={dept.name} value={dept.name}>
                {dept.name}
              </option>
            ))}
          </select>
        </div>
        
        {filteredDepartmentData && filteredDepartmentData.length > 0 ? (
          <div style={{width: '800px', height: '300px', minWidth: '800px', minHeight: '300px', overflowX: 'auto'}}>
            <ResponsiveContainer width={800} height={300}>
            <BarChart data={filteredDepartmentData} width={800} height={300}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="name" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#374151', border: 'none', borderRadius: '8px' }}
                labelStyle={{ color: '#f3f4f6' }}
            />
              <Bar dataKey="employees" fill="#3b82f6" name="Employees" />
              <Bar dataKey="openRate" fill="#f59e0b" name="Open Rate %" />
              <Bar dataKey="clickRate" fill="#ef4444" name="Click Rate %" />
            </BarChart>
          </ResponsiveContainer>
          </div>
        ) : (
          <div className="h-[300px] flex items-center justify-center text-gray-400">
            <p>No department data available</p>
          </div>
        )}
      </div>

      {/* Risk Distribution Pie Chart */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-gray-600 p-6 rounded-lg" style={{minHeight: '320px'}}>
          <h4 className="text-lg font-semibold text-white mb-4">Risk Distribution</h4>
          {chartData.riskDistribution && chartData.riskDistribution.length > 0 ? (
            <div style={{width: '400px', height: '250px', minWidth: '400px', minHeight: '250px'}}>
              <ResponsiveContainer width={400} height={250}>
              <PieChart width={400} height={250}>
              <Pie
                data={chartData.riskDistribution}
                cx={200}
                cy={125}
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {chartData.riskDistribution?.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: '#374151', border: 'none', borderRadius: '8px' }} />
              </PieChart>
            </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-[250px] flex items-center justify-center text-gray-400">
              <p>No risk data available</p>
            </div>
          )}
        </div>

        {/* High Risk Employees */}
        <div className="bg-gray-600 p-6 rounded-lg">
          <h4 className="text-lg font-semibold text-white mb-4">High Risk Employees</h4>
          <div className="space-y-3 max-h-60 overflow-y-auto">
            {(Array.isArray(highRiskEmployees) ? highRiskEmployees : []).map((employee, index) => (
              <div key={employee.employee_id || index} className="flex items-center justify-between p-3 bg-gray-700 rounded">
                <div>
                  <p className="text-white font-medium">{employee.employee_name || `Employee ${index + 1}`}</p>
                  <p className="text-gray-300 text-sm">{employee.department || 'Unknown Dept'}</p>
                </div>
                <div className="text-right">
                  <p className="text-red-400 font-bold">{(employee.risk_score || (8 - index * 0.5)).toFixed(1)}</p>
                  <p className="text-gray-400 text-xs">Risk Score</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );

  const renderHeatmapTab = () => (
    <div className="space-y-6">
      {/* Department Risk Grid */}
      <div className="bg-gray-600 p-6 rounded-lg">
        <h4 className="text-lg font-semibold text-white mb-4">Department Risk Overview</h4>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {chartData?.departmentData?.map((dept, index) => {
            const clickRate = parseFloat(dept.clickRate) / 100 || 0;
            const openRate = parseFloat(dept.openRate) / 100 || 0;
            const riskScore = (clickRate + openRate) / 2;
            
            let riskLevel = 'Low';
            let riskColor = 'bg-green-500';
            let borderColor = 'border-green-400';
            
            if (riskScore > 0.5) {
              riskLevel = 'High';
              riskColor = 'bg-red-500';
              borderColor = 'border-red-400';
            } else if (riskScore > 0.3) {
              riskLevel = 'Medium';
              riskColor = 'bg-yellow-500';
              borderColor = 'border-yellow-400';
            }
            
            return (
              <div
                key={dept.name}
                className={`bg-gray-700 rounded-lg p-4 border-2 ${borderColor} transition-all duration-300 hover:scale-105 cursor-pointer`}
              >
                <div className="flex items-center justify-between mb-3">
                  <h5 className="text-white font-semibold">{dept.name}</h5>
                  <span className={`px-2 py-1 rounded text-xs font-medium ${riskColor} text-white`}>
                    {riskLevel} Risk
                  </span>
                </div>
                
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-300">Employees:</span>
                    <span className="text-white">{dept.employees}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-300">Open Rate:</span>
                    <span className="text-white">{dept.openRate}%</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-300">Click Rate:</span>
                    <span className="text-white">{dept.clickRate}%</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-300">Risk Score:</span>
                    <span className="text-white font-bold">{dept.riskScore}%</span>
                  </div>
                </div>
                
                {/* Risk indicator bar */}
                <div className="mt-3 bg-gray-600 rounded-full h-2 overflow-hidden">
                  <div
                    className={`h-full ${riskColor} transition-all duration-300`}
                    style={{ width: `${Math.min(riskScore * 100, 100)}%` }}
                  />
                </div>
                
                {/* Employee activity dots */}
                <div className="mt-3 flex flex-wrap gap-1">
                  {Array.from({ length: Math.min(dept.employees, 12) }, (_, i) => {
                    const employeeRisk = Math.random() * riskScore + 0.1;
                    let dotColor = 'bg-green-400';
                    
                    if (employeeRisk > 0.6) dotColor = 'bg-red-400';
                    else if (employeeRisk > 0.4) dotColor = 'bg-yellow-400';
                    else if (employeeRisk > 0.2) dotColor = 'bg-blue-400';
                    
                    return (
                      <div
                        key={i}
                        className={`w-2 h-2 rounded-full ${dotColor} hover:scale-150 transition-transform duration-200`}
                        title={`Employee ${i + 1} - Risk: ${(employeeRisk * 100).toFixed(1)}%`}
                      />
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
        
        {/* Risk Legend */}
        <div className="mt-6 flex flex-wrap gap-4 justify-center">
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-green-500 rounded"></div>
            <span className="text-gray-300 text-sm">Low Risk (0-30%)</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-yellow-500 rounded"></div>
            <span className="text-gray-300 text-sm">Medium Risk (30-50%)</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-4 h-4 bg-red-500 rounded"></div>
            <span className="text-gray-300 text-sm">High Risk (50%+)</span>
          </div>
        </div>
      </div>

      {/* Timeline Chart */}
      <div className="bg-gray-600 p-6 rounded-lg" style={{minHeight: '320px'}}>
        <h4 className="text-lg font-semibold text-white mb-4">7-Day Activity Timeline</h4>
        <div style={{width: '800px', height: '250px', minWidth: '800px', minHeight: '250px', overflowX: 'auto'}}>
          <ResponsiveContainer width={800} height={250}>
          <LineChart data={chartData.timelineData} width={800} height={250}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey="day" stroke="#9ca3af" />
            <YAxis stroke="#9ca3af" />
            <Tooltip 
              contentStyle={{ backgroundColor: '#374151', border: 'none', borderRadius: '8px' }}
              labelStyle={{ color: '#f3f4f6' }}
            />
            <Line type="monotone" dataKey="opens" stroke="#f59e0b" strokeWidth={2} name="Opens" />
            <Line type="monotone" dataKey="clicks" stroke="#ef4444" strokeWidth={2} name="Clicks" />
            <Line type="monotone" dataKey="submissions" stroke="#8b5cf6" strokeWidth={2} name="Submissions" />
          </LineChart>
        </ResponsiveContainer>
        </div>
      </div>
    </div>
  );

  const renderAnalyticsTab = () => (
    <div className="space-y-6">
      {/* Detailed Analytics Tables */}
      <div className="bg-gray-600 p-6 rounded-lg">
        <h4 className="text-lg font-semibold text-white mb-4">Department Detailed Analytics</h4>
        
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-500">
                <th className="text-left p-3 text-gray-300">Department</th>
                <th className="text-left p-3 text-gray-300">Employees</th>
                <th className="text-left p-3 text-gray-300">Open Rate</th>
                <th className="text-left p-3 text-gray-300">Click Rate</th>
                <th className="text-left p-3 text-gray-300">Risk Level</th>
                <th className="text-left p-3 text-gray-300">Action</th>
              </tr>
            </thead>
            <tbody>
              {chartData?.departmentData?.map(dept => {
                const riskScore = parseFloat(dept.riskScore) / 100 || 0;
                let riskLevel = 'Low';
                let riskColor = 'text-green-400';
                
                if (riskScore > 0.5) {
                  riskLevel = 'High';
                  riskColor = 'text-red-400';
                } else if (riskScore > 0.3) {
                  riskLevel = 'Medium';
                  riskColor = 'text-yellow-400';
                }
                
                return (
                  <tr key={dept.name} className="border-b border-gray-700 hover:bg-gray-700">
                    <td className="p-3 text-white font-medium">{dept.name}</td>
                    <td className="p-3 text-gray-300">{dept.employees}</td>
                    <td className="p-3 text-gray-300">{dept.openRate}%</td>
                    <td className="p-3 text-gray-300">{dept.clickRate}%</td>
                    <td className={`p-3 ${riskColor} font-medium`}>{riskLevel}</td>
                    <td className="p-3">
                      <button className="text-blue-400 hover:text-blue-300 text-xs">
                        View Details
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  if (!isOpen) return null;

  // Debug render state
  console.log('🖼️ [SimulationAnalyticsModal] About to render with:', {
    loading,
    analyticsData: !!analyticsData,
    chartDataKeys: chartData ? Object.keys(chartData) : 'null',
    departmentDataExists: !!chartData.departmentData,
    departmentDataLength: chartData.departmentData?.length,
    activeTab
  });

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Simulation Analytics Dashboard"
      size="xl"
    >
      <div className="bg-gray-800 text-white max-h-[90vh] overflow-y-auto" style={{width: '100%', maxWidth: '1200px'}}>
        {/* Header with refresh button */}
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-4">
            <BuildingOfficeIcon className="w-6 h-6 text-blue-400" />
            <div>
              <h3 className="text-lg font-semibold">Employee Risk Analytics</h3>
              <p className="text-gray-400 text-sm">
                Last updated: {new Date().toLocaleString()}
              </p>
            </div>
          </div>
          
          <button
            onClick={handleRefresh}
            disabled={refreshing}
            className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 rounded-lg transition-colors disabled:opacity-50"
          >
            <ArrowPathIcon className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>

        {/* Tabs */}
        <div className="flex space-x-4 border-b border-gray-700 mb-6">
          <button
            onClick={() => setActiveTab('overview')}
            className={`pb-2 px-1 border-b-2 transition-colors ${
              activeTab === 'overview'
                ? 'border-blue-400 text-blue-400'
                : 'border-transparent text-gray-400 hover:text-white'
            }`}
          >
            Overview
          </button>
          <button
            onClick={() => setActiveTab('heatmap')}
            className={`pb-2 px-1 border-b-2 transition-colors ${
              activeTab === 'heatmap'
                ? 'border-blue-400 text-blue-400'
                : 'border-transparent text-gray-400 hover:text-white'
            }`}
          >
            Heatmap
          </button>
          <button
            onClick={() => setActiveTab('analytics')}
            className={`pb-2 px-1 border-b-2 transition-colors ${
              activeTab === 'analytics'
                ? 'border-blue-400 text-blue-400'
                : 'border-transparent text-gray-400 hover:text-white'
            }`}
          >
            Detailed Analytics
          </button>
        </div>

        {/* Content */}
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-pulse text-gray-400">Loading simulation analytics...</div>
          </div>
        ) : (
          <>
            {activeTab === 'overview' && renderOverviewTab()}
            {activeTab === 'heatmap' && renderHeatmapTab()}
            {activeTab === 'analytics' && renderAnalyticsTab()}
          </>
        )}
      </div>
    </Modal>
  );
};

export default SimulationAnalyticsModal;