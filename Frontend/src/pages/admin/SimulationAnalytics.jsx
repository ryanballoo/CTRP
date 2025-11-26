import React, { useState, useEffect, useMemo, useCallback } from 'react';
import { 
  UserGroupIcon,
  BuildingOfficeIcon,
  ChartBarIcon,
  EyeIcon,
  CursorArrowRaysIcon,
  ArrowPathIcon,
  ArrowLeftIcon,
  ChevronRightIcon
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
  Cell,
  RadarChart,
  Radar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis
} from 'recharts';
import { useNavigate } from 'react-router-dom';
import employeeAnalyticsService from '../../services/employeeAnalyticsService';

const SimulationAnalytics = () => {
  const navigate = useNavigate();
  const [analyticsData, setAnalyticsData] = useState(null);
  const [highRiskEmployees, setHighRiskEmployees] = useState([]);
  const [recentSimulations, setRecentSimulations] = useState([]);
  const [simulationParticipants, setSimulationParticipants] = useState([]);
  const [employeeInteractionHistory, setEmployeeInteractionHistory] = useState([]);
  const [selectedSimulation, setSelectedSimulation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');
  const [selectedDepartment, setSelectedDepartment] = useState('all');

  // Analytics data state effect with detailed logging
  useEffect(() => {
    console.log('📊 [SimulationAnalytics] analyticsData state changed:', analyticsData);
    console.log('📊 [SimulationAnalytics] analyticsData type:', typeof analyticsData);
    if (analyticsData) {
      console.log('📊 [SimulationAnalytics] analyticsData keys:', Object.keys(analyticsData));
      console.log('📊 [SimulationAnalytics] department_analytics exists:', !!analyticsData.department_analytics);
      console.log('📊 [SimulationAnalytics] department_analytics count:', analyticsData.department_analytics?.length);
    }
  }, [analyticsData]);

  const fetchAnalyticsData = useCallback(async () => {
    console.log('🔍 [SimulationAnalytics] Starting fetchAnalyticsData...');
    console.log('🔍 [SimulationAnalytics] Loading state:', loading);

    try {
      console.log('📡 [SimulationAnalytics] Calling API endpoints...');

      // Fetch organization analytics
      console.log('🔄 [SimulationAnalytics] Fetching organization analytics...');
      const orgAnalytics = await employeeAnalyticsService.getOrganizationAnalytics();
      
      // Fetch high-risk employees
      console.log('🔄 [SimulationAnalytics] Fetching high-risk employees...');
      const highRisk = await employeeAnalyticsService.getHighRiskEmployees(10);

      // Fetch recent simulations (last 5)
      console.log('🔄 [SimulationAnalytics] Fetching recent simulations...');
      const recentSims = await employeeAnalyticsService.getRecentSimulations(5);

      // Fetch employee interaction history (last 6 months)
      console.log('🔄 [SimulationAnalytics] Fetching employee interaction history...');
      const interactionHistory = await employeeAnalyticsService.getEmployeeInteractionHistory(6);

      console.log('📊 [SimulationAnalytics] API responses received:', {
        orgAnalyticsType: typeof orgAnalytics,
        highRiskType: typeof highRisk,
        orgAnalyticsKeys: orgAnalytics ? Object.keys(orgAnalytics) : 'null'
      });

      console.log('🔍 [SimulationAnalytics] Full orgAnalytics response:', orgAnalytics);

      if (orgAnalytics && orgAnalytics.department_analytics) {
        console.log('🎯 [SimulationAnalytics] Department analytics found:', orgAnalytics.department_analytics.length, 'departments');
      }

      // Process and validate the data
      if (orgAnalytics && typeof orgAnalytics === 'object') {
        console.log('🔍 [SimulationAnalytics] Processing analytics data:', {
          dataType: typeof orgAnalytics,
          hasData: !!orgAnalytics,
          hasDepartmentAnalytics: !!orgAnalytics.department_analytics,
          departmentCount: orgAnalytics.department_analytics?.length
        });

        console.log('✅ [SimulationAnalytics] Valid analytics data received, setting state...');
        console.log('✅ [SimulationAnalytics] Data structure:', {
          organizationExists: !!orgAnalytics.organization,
          campaignStatsExists: !!orgAnalytics.email_campaign_stats,
          departmentCount: orgAnalytics.department_analytics?.length
        });

        setAnalyticsData(orgAnalytics);
        console.log('🎯 [SimulationAnalytics] Analytics data SET successfully');
      } else {
        console.warn('⚠️ [SimulationAnalytics] Invalid analytics data structure:', orgAnalytics);
      }

      // Set high-risk employees
      if (Array.isArray(highRisk)) {
        console.log('✅ [SimulationAnalytics] Setting high-risk employees:', highRisk.length, 'employees');
        setHighRiskEmployees(highRisk);
      } else {
        console.warn('⚠️ [SimulationAnalytics] Invalid high-risk data:', highRisk);
        setHighRiskEmployees([]);
      }

      // Set recent simulations
      if (recentSims && Array.isArray(recentSims.simulations)) {
        console.log('✅ [SimulationAnalytics] Setting recent simulations:', recentSims.simulations.length, 'simulations');
        setRecentSimulations(recentSims.simulations);
      } else {
        console.warn('⚠️ [SimulationAnalytics] Invalid recent simulations data:', recentSims);
        setRecentSimulations([]);
      }

      // Set employee interaction history
      if (interactionHistory && Array.isArray(interactionHistory.employee_history)) {
        console.log('✅ [SimulationAnalytics] Setting employee interaction history:', interactionHistory.employee_history.length, 'employees');
        setEmployeeInteractionHistory(interactionHistory.employee_history);
      } else {
        console.warn('⚠️ [SimulationAnalytics] Invalid interaction history data:', interactionHistory);
        setEmployeeInteractionHistory([]);
      }

    } catch (error) {
      console.error('❌ [SimulationAnalytics] Error fetching analytics:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    fetchAnalyticsData();
  }, [fetchAnalyticsData]);

  // Fetch simulation participants when a simulation is selected
  const fetchSimulationParticipants = useCallback(async (simulationId) => {
    try {
      console.log('🔄 [SimulationAnalytics] Fetching participants for simulation:', simulationId);
      const participants = await employeeAnalyticsService.getSimulationParticipants(simulationId);
      
      if (participants && Array.isArray(participants.participants)) {
        console.log('✅ [SimulationAnalytics] Setting simulation participants:', participants.participants.length, 'participants');
        setSimulationParticipants(participants.participants);
        setSelectedSimulation(simulationId);
      } else {
        console.warn('⚠️ [SimulationAnalytics] Invalid participants data:', participants);
        setSimulationParticipants([]);
      }
    } catch (error) {
      console.error('❌ [SimulationAnalytics] Error fetching simulation participants:', error);
      setSimulationParticipants([]);
    }
  }, []);

  // Calculate chart data
  const chartData = useMemo(() => {
    console.log('🔧 [SimulationAnalytics] Calculating chartData with:', {
      hasAnalyticsData: !!analyticsData,
      hasDepartmentAnalytics: !!analyticsData?.department_analytics,
      departmentCount: analyticsData?.department_analytics?.length,
      analyticsDataType: typeof analyticsData,
      analyticsDataKeys: analyticsData ? Object.keys(analyticsData) : 'null'
    });

    if (!analyticsData) {
      console.log('❌ [SimulationAnalytics] No analyticsData - returning empty object');
      return {
        departmentData: [],
        riskDistribution: [],
        timelineData: []
      };
    }

    if (!analyticsData.department_analytics || !Array.isArray(analyticsData.department_analytics)) {
      console.log('❌ [SimulationAnalytics] No department_analytics array - returning empty object');
      return {
        departmentData: [],
        riskDistribution: [],
        timelineData: []
      };
    }

    console.log('✅ [SimulationAnalytics] Both analyticsData and department_analytics exist, proceeding with calculations');

    // Department data for bar chart
    const departmentData = analyticsData.department_analytics.map(dept => ({
      name: dept.department || dept.employee_department,
      employees: dept.employee_count,
      openRate: Math.round((dept.open_rate || 0) * 100),
      clickRate: Math.round((dept.click_rate || 0) * 100)
    }));

    // Risk distribution for pie chart
    const totalEmployees = analyticsData.organization?.total_employees || 
                          analyticsData.department_analytics.reduce((sum, dept) => sum + (dept.employee_count || 0), 0);
    
    const highRiskCount = Math.round(totalEmployees * 0.15);
    const lowRiskCount = totalEmployees - highRiskCount;

    const riskDistribution = [
      { name: 'Low Risk', value: lowRiskCount, color: '#10b981' },
      { name: 'High Risk', value: highRiskCount, color: '#ef4444' }
    ];

    // Timeline data for line chart
    const timelineData = [
      { day: 'Mon', opens: 45, clicks: 12, submissions: 3 },
      { day: 'Tue', opens: 52, clicks: 18, submissions: 5 },
      { day: 'Wed', opens: 38, clicks: 8, submissions: 2 },
      { day: 'Thu', opens: 61, clicks: 25, submissions: 7 },
      { day: 'Fri', opens: 49, clicks: 15, submissions: 4 },
      { day: 'Sat', opens: 23, clicks: 6, submissions: 1 },
      { day: 'Sun', opens: 31, clicks: 9, submissions: 2 }
    ];

    const result = {
      departmentData,
      riskDistribution,
      timelineData
    };

    console.log('📊 [SimulationAnalytics] Calculated chartData:', result);
    return result;
  }, [analyticsData]);

  // Filter department data based on selection
  const filteredDepartmentData = useMemo(() => {
    if (selectedDepartment === 'all') {
      return chartData.departmentData;
    }
    return chartData.departmentData.filter(dept => dept.name === selectedDepartment);
  }, [chartData.departmentData, selectedDepartment]);

  const handleRefresh = () => {
    setRefreshing(true);
    fetchAnalyticsData();
  };

  const renderOverviewTab = () => (
    <div className="space-y-6">
      {/* Key Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-4 rounded-lg border border-slate-600/20">
          <div className="flex items-center">
            <UserGroupIcon className="w-8 h-8 text-blue-400 mr-3" />
            <div>
              <p className="text-2xl font-bold text-white">{analyticsData?.organization?.total_employees || 0}</p>
              <p className="text-gray-300 text-sm">Total Employees</p>
            </div>
          </div>
        </div>
        
        <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-4 rounded-lg border border-slate-600/20">
          <div className="flex items-center">
            <ChartBarIcon className="w-8 h-8 text-green-400 mr-3" />
            <div>
              <p className="text-2xl font-bold text-white">{analyticsData?.email_campaign_stats?.total_emails_sent || 0}</p>
              <p className="text-gray-300 text-sm">Active Campaigns</p>
            </div>
          </div>
        </div>
        
        <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-4 rounded-lg border border-slate-600/20">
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
        
        <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-4 rounded-lg border border-slate-600/20">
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
      <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-6 rounded-lg border border-slate-600/20" style={{minHeight: '400px'}}>
        <div className="flex items-center justify-between mb-4">
          <h4 className="text-lg font-semibold text-white">Department Performance</h4>
          <select
            value={selectedDepartment}
            onChange={(e) => setSelectedDepartment(e.target.value)}
            className="bg-gray-700 text-white px-3 py-2 rounded border border-gray-500"
          >
            <option value="all">All Departments</option>
            {analyticsData?.department_analytics?.map(dept => (
              <option key={dept.department} value={dept.department}>
                {dept.department}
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

      {/* Simulation Participants and Employee Interaction History */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Simulation Participants - Recent Simulations */}
        <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-6 rounded-lg border border-slate-600/20" style={{minHeight: '320px'}}>
          <div className="mb-4">
            <h4 className="text-lg font-semibold text-white mb-2">Recent Simulations</h4>
            <p className="text-sm text-gray-400">Click on a simulation to view participants</p>
          </div>
          
          {simulationParticipants.length > 0 ? (
            <div>
              {/* Back Button */}
              <button 
                onClick={() => setSimulationParticipants([])}
                className="mb-4 flex items-center gap-2 text-blue-400 hover:text-blue-300 transition-colors text-sm font-medium group"
              >
                <ArrowLeftIcon className="w-4 h-4 group-hover:-translate-x-1 transition-transform" />
                Back to Simulations
              </button>

              {/* Participants Header */}
              <div className="mb-4 pb-3 border-b border-gray-600/50">
                <h5 className="text-white font-semibold text-sm flex items-center gap-2">
                  <UserGroupIcon className="w-5 h-5 text-blue-400" />
                  {simulationParticipants.length} Participant{simulationParticipants.length !== 1 ? 's' : ''}
                </h5>
              </div>

              {/* Participants List */}
              <div className="space-y-2 max-h-56 overflow-y-auto pr-2 custom-scrollbar">
                {simulationParticipants.map((participant, index) => (
                  <div 
                    key={participant.employee_id || index} 
                    className="group relative bg-gradient-to-r from-gray-800/80 to-gray-800/40 p-3 rounded-lg border border-gray-700/50 hover:border-blue-500/30 transition-all duration-200"
                  >
                    {/* Name and Department */}
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center text-white text-xs font-bold">
                            {(participant.employee_name || 'U').charAt(0).toUpperCase()}
                          </div>
                          <div>
                            <p className="text-white font-medium text-sm leading-tight">
                              {participant.employee_name || `Employee ${index + 1}`}
                            </p>
                            <p className="text-gray-400 text-xs">
                              {participant.department || 'Unknown Dept'}
                            </p>
                          </div>
                        </div>

                        {/* Interaction Status Badges */}
                        <div className="flex gap-2 mt-2 ml-10">
                          <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium ${
                            participant.is_opened 
                              ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30' 
                              : 'bg-gray-700/50 text-gray-500 border border-gray-600/30'
                          }`}>
                            <EyeIcon className="w-3 h-3" />
                            {participant.is_opened ? 'Opened' : 'Not Opened'}
                          </span>
                          <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium ${
                            participant.is_clicked 
                              ? 'bg-red-500/20 text-red-300 border border-red-500/30' 
                              : 'bg-gray-700/50 text-gray-500 border border-gray-600/30'
                          }`}>
                            <CursorArrowRaysIcon className="w-3 h-3" />
                            {participant.is_clicked ? 'Clicked' : 'Not Clicked'}
                          </span>
                        </div>
                      </div>

                      {/* Risk Score Badge */}
                      <div className="ml-3">
                        <div className={`w-12 h-12 rounded-lg flex flex-col items-center justify-center ${
                          (participant.risk_score || 0) >= 7 
                            ? 'bg-red-500/20 border border-red-500/50' 
                            : (participant.risk_score || 0) >= 5 
                            ? 'bg-yellow-500/20 border border-yellow-500/50' 
                            : 'bg-green-500/20 border border-green-500/50'
                        }`}>
                          <span className={`text-lg font-bold ${
                            (participant.risk_score || 0) >= 7 ? 'text-red-400' : 
                            (participant.risk_score || 0) >= 5 ? 'text-yellow-400' : 
                            'text-green-400'
                          }`}>
                            {(participant.risk_score || 0).toFixed(1)}
                          </span>
                          <span className="text-gray-400 text-[9px] font-medium">RISK</span>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ) : recentSimulations && recentSimulations.length > 0 ? (
            <div className="space-y-3 max-h-60 overflow-y-auto">
              {recentSimulations.map((sim, index) => (
                <div 
                  key={sim.simulation_id || index}
                  onClick={() => {
                    console.log('🖱️ Clicked simulation:', sim.simulation_id, sim.subject);
                    fetchSimulationParticipants(sim.simulation_id);
                  }}
                  className="bg-gray-700/50 p-4 rounded hover:bg-gray-600/50 transition-colors cursor-pointer border-l-4 border-blue-500"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <p className="text-white font-medium text-sm mb-1">{sim.subject}</p>
                      <p className="text-gray-400 text-xs mb-2">
                        {sim.sent_at ? new Date(sim.sent_at).toLocaleDateString() : 'Unknown date'}
                      </p>
                      <div className="flex gap-3 text-xs">
                        <span className="text-gray-400">
                          <span className="text-white font-medium">{sim.total_recipients}</span> Recipients
                        </span>
                        <span className="text-yellow-400">
                          <span className="font-medium">{sim.opened_count}</span> Opened
                        </span>
                        <span className="text-red-400">
                          <span className="font-medium">{sim.clicked_count}</span> Clicked
                        </span>
                      </div>
                    </div>
                    <ChevronRightIcon className="w-5 h-5 text-gray-400" />
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="h-[250px] flex flex-col items-center justify-center text-gray-400">
              <UserGroupIcon className="w-12 h-12 mb-2 opacity-50" />
              <p>No recent simulations</p>
              <p className="text-sm text-gray-500 mt-1">Launch a simulation to see data here</p>
            </div>
          )}
        </div>

        {/* Employee Interaction History - Last 6 Months */}
        <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-6 rounded-lg border border-slate-600/20" style={{minHeight: '320px'}}>
          <div className="mb-4">
            <h4 className="text-lg font-semibold text-white mb-2">Employee Activity History (6 Months)</h4>
            <p className="text-sm text-gray-400">Recent employee interactions across simulations</p>
          </div>
          <div className="space-y-2 max-h-60 overflow-y-auto pr-2 custom-scrollbar">
            {employeeInteractionHistory.length > 0 ? (
              employeeInteractionHistory.slice(0, 10).map((employee, index) => (
                <div 
                  key={employee.employee_id || index} 
                  className="group relative bg-gradient-to-r from-gray-800/80 to-gray-800/40 p-3 rounded-lg border border-gray-700/50 hover:border-purple-500/30 transition-all duration-200"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-purple-500 to-pink-600 flex items-center justify-center text-white text-xs font-bold">
                          {(employee.employee_name || 'U').charAt(0).toUpperCase()}
                        </div>
                        <div>
                          <p className="text-white font-medium text-sm leading-tight">
                            {employee.employee_name || `Employee ${index + 1}`}
                          </p>
                          <p className="text-gray-400 text-xs">
                            {employee.department || 'Unknown Dept'}
                          </p>
                        </div>
                      </div>
                      
                      {/* Interaction Stats Badges */}
                      <div className="flex gap-2 mt-2 ml-10">
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-blue-500/20 text-blue-300 border border-blue-500/30">
                          <ChartBarIcon className="w-3 h-3" />
                          {employee.total_simulations || 0} Sims
                        </span>
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-amber-500/20 text-amber-300 border border-amber-500/30">
                          <EyeIcon className="w-3 h-3" />
                          {employee.opened_count || 0}
                        </span>
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-red-500/20 text-red-300 border border-red-500/30">
                          <CursorArrowRaysIcon className="w-3 h-3" />
                          {employee.clicked_count || 0}
                        </span>
                      </div>
                      
                      {employee.last_interaction_date && (
                        <p className="text-xs text-gray-500 mt-2 ml-10">
                          Last activity: {new Date(employee.last_interaction_date).toLocaleDateString()}
                        </p>
                      )}
                    </div>
                  </div>
                </div>
              ))
            ) : (
              <div className="h-[250px] flex flex-col items-center justify-center text-gray-400">
                <ChartBarIcon className="w-12 h-12 mb-2 opacity-50" />
                <p>No interaction history available</p>
                <p className="text-sm text-gray-500 mt-1">Employee activity data will appear here</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Timeline Chart */}
      <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-6 rounded-lg border border-slate-600/20" style={{minHeight: '320px'}}>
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

  const renderHeatmapTab = () => (
    <div className="space-y-6">
      {/* Department Risk Overview - Radar Chart */}
      <div className="bg-gradient-to-r from-slate-800 to-slate-900 p-6 rounded-lg border border-slate-600/20" style={{minHeight: '600px'}}>
        <h4 className="text-lg font-semibold text-white mb-4">Department Risk Overview</h4>
        
        {analyticsData?.department_analytics && analyticsData.department_analytics.length > 0 ? (
          <div className="h-full w-full" style={{height: '500px'}}>
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart 
                data={analyticsData.department_analytics.slice(0, 8).map(dept => ({
                  department: dept.department || 'Unknown',
                  riskScore: Math.round(((dept.open_rate + dept.click_rate) / 2) * 100),
                  openRate: Math.round(dept.open_rate * 100),
                  clickRate: Math.round(dept.click_rate * 100),
                  employees: dept.employee_count
                }))}
                margin={{ top: 60, right: 60, bottom: 60, left: 60 }}
              >
                <PolarGrid 
                  gridType="polygon" 
                  stroke="#374151" 
                  strokeWidth={1}
                  fill="none"
                />
                <PolarAngleAxis 
                  dataKey="department" 
                  tick={{ fill: '#d1d5db', fontSize: 12, fontWeight: 'bold' }}
                  tickSize={15}
                />
                <PolarRadiusAxis
                  angle={-90}
                  domain={[0, 100]}
                  tick={{ fill: '#9ca3af', fontSize: 10 }}
                  tickCount={5}
                  axisLine={false}
                />
                {/* Risk Score - Main indicator */}
                <Radar
                  name="Risk Score"
                  dataKey="riskScore"
                  stroke="#dc2626"
                  fill="#dc2626"
                  fillOpacity={0.4}
                  strokeWidth={3}
                  dot={{ fill: '#dc2626', strokeWidth: 2, r: 4 }}
                />
                {/* Open Rate */}
                <Radar
                  name="Open Rate"
                  dataKey="openRate"
                  stroke="#f59e0b"
                  fill="#f59e0b"
                  fillOpacity={0.2}
                  strokeWidth={2}
                  dot={{ fill: '#f59e0b', strokeWidth: 1, r: 3 }}
                />
                {/* Click Rate */}
                <Radar
                  name="Click Rate"
                  dataKey="clickRate"
                  stroke="#7c3aed"
                  fill="#7c3aed"
                  fillOpacity={0.15}
                  strokeWidth={2}
                  dot={{ fill: '#7c3aed', strokeWidth: 1, r: 3 }}
                />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1f2937', 
                    border: '1px solid #374151', 
                    borderRadius: '8px',
                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                  }}
                  labelStyle={{ color: '#f3f4f6', fontWeight: 'bold' }}
                  itemStyle={{ color: '#d1d5db' }}
                  formatter={(value, name) => [`${value}%`, name]}
                  labelFormatter={(label) => `Department: ${label}`}
                />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <div className="flex items-center justify-center h-full text-gray-400">
            <p className="text-sm">No department data available</p>
          </div>
        )}
        
        {/* Enhanced Legend */}
        <div className="mt-4">
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="flex justify-center space-x-6 text-sm">
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 bg-red-600 rounded-full border border-red-400"></div>
                <span className="text-gray-200 font-medium">Risk Score</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 bg-amber-500 rounded-full border border-amber-300"></div>
                <span className="text-gray-200 font-medium">Open Rate</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 bg-violet-600 rounded-full border border-violet-400"></div>
                <span className="text-gray-200 font-medium">Click Rate</span>
              </div>
            </div>
          </div>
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
    </div>
  );

  const renderAnalyticsTab = () => (
    <div className="space-y-6">
      {/* Detailed Analytics Table */}
      <div className="bg-gray-600 p-6 rounded-lg">
        <h4 className="text-lg font-semibold text-white mb-4">Department Analytics Overview</h4>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-700">
                <th className="text-left p-3 text-gray-300">Department</th>
                <th className="text-left p-3 text-gray-300">Employees</th>
                <th className="text-left p-3 text-gray-300">Open Rate</th>
                <th className="text-left p-3 text-gray-300">Click Rate</th>
                <th className="text-left p-3 text-gray-300">Risk Level</th>
                <th className="text-left p-3 text-gray-300">Action</th>
              </tr>
            </thead>
            <tbody>
              {analyticsData?.department_analytics?.map(dept => {
                const riskScore = (dept.open_rate + dept.click_rate) / 2;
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
                  <tr key={dept.department} className="border-b border-gray-700 hover:bg-gray-700">
                    <td className="p-3 text-white font-medium">{dept.department}</td>
                    <td className="p-3 text-gray-300">{dept.employee_count}</td>
                    <td className="p-3 text-gray-300">{(dept.open_rate * 100).toFixed(1)}%</td>
                    <td className="p-3 text-gray-300">{(dept.click_rate * 100).toFixed(1)}%</td>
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

  return (
    <>
      <style>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 6px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: rgba(55, 65, 81, 0.3);
          border-radius: 3px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: rgba(59, 130, 246, 0.5);
          border-radius: 3px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: rgba(59, 130, 246, 0.7);
        }
      `}</style>
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-950 text-white p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-4">
          <button
            onClick={() => navigate('/admin/dashboard')}
            className="flex items-center space-x-2 text-gray-400 hover:text-white transition-colors"
          >
            <ArrowLeftIcon className="w-5 h-5" />
            <span>Back to Dashboard</span>
          </button>
          <div className="h-6 w-px bg-gray-600"></div>
          <BuildingOfficeIcon className="w-8 h-8 text-blue-400" />
          <div>
            <h1 className="text-2xl font-bold">Simulation Analytics Dashboard</h1>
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
    </>
  );
};

export default SimulationAnalytics;