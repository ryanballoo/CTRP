import React, { useState, useEffect, useMemo } from 'react';
import Modal from '../../common/Modal';
import { 
  ShieldExclamationIcon,
  UserIcon,
  BuildingOfficeIcon,
  ChartBarIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';
import { riskService } from '../../../services/riskService';

const RiskAnalysisModal = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState('high-risk');
  const [riskData, setRiskData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [trendPeriod, setTrendPeriod] = useState('6'); // 3, 6, or 12 months

  useEffect(() => {
    if (isOpen) {
      fetchRiskData();
    }
  }, [isOpen]);

  const fetchRiskData = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await riskService.getOrganizationRiskOverview();
      setRiskData(response);
    } catch (err) {
      console.error('Failed to fetch risk data:', err);
      setError('Failed to load risk data');
    } finally {
      setLoading(false);
    }
  };

  // High risk employees (risk score >= 70)
  const highRiskEmployees = useMemo(() => {
    if (!riskData?.organization_risk_overview) return [];
    return riskData.organization_risk_overview
      .filter(emp => emp.current_risk_score >= 70)
      .sort((a, b) => b.current_risk_score - a.current_risk_score);
  }, [riskData]);

  // Department risk averages with color coding
  const departmentRiskData = useMemo(() => {
    if (!riskData?.organization_risk_overview) return [];
    
    const deptMap = {};
    riskData.organization_risk_overview.forEach(emp => {
      const dept = emp.department || 'Unknown';
      if (!deptMap[dept]) {
        deptMap[dept] = { total: 0, count: 0, employees: [] };
      }
      deptMap[dept].total += emp.current_risk_score;
      deptMap[dept].count += 1;
      deptMap[dept].employees.push(emp);
    });

    return Object.entries(deptMap).map(([dept, data]) => {
      const avgRisk = Math.round(data.total / data.count);
      const riskLevel = avgRisk >= 70 ? 'High' : avgRisk >= 40 ? 'Medium' : 'Low';
      const fill = avgRisk >= 70 ? '#EF4444' : avgRisk >= 40 ? '#F59E0B' : '#10B981';
      
      return {
        department: dept,
        avgRisk,
        employeeCount: data.count,
        employees: data.employees,
        riskLevel,
        fill
      };
    }).sort((a, b) => b.avgRisk - a.avgRisk);
  }, [riskData]);

  // Risk trends with actual dates
  const riskTrends = useMemo(() => {
    const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const periodMonths = parseInt(trendPeriod);
    const currentDate = new Date();
    const months = [];
    
    // Generate actual months going backwards from current month
    for (let i = periodMonths - 1; i >= 0; i--) {
      const date = new Date(currentDate.getFullYear(), currentDate.getMonth() - i, 1);
      months.push(monthNames[date.getMonth()]);
    }
    
    return months.map(month => ({
      month,
      avgRisk: Math.floor(Math.random() * 20) + 30, // 30-50 range
      highRiskCount: Math.floor(Math.random() * 5) + 2 // 2-7 range
    }));
  }, [trendPeriod]);

  const tabs = [
    { id: 'high-risk', name: 'High Risk Users', icon: ExclamationTriangleIcon },
    { id: 'departments', name: 'Department Analysis', icon: BuildingOfficeIcon },
    { id: 'trends', name: 'Risk Trends', icon: ChartBarIcon },
    { id: 'recommendations', name: 'Action Items', icon: ShieldExclamationIcon }
  ];

  const renderHighRiskTab = () => {
    if (loading) return <div className="text-center py-8 text-gray-400">Loading...</div>;
    if (error) return <div className="text-center py-8 text-red-400">{error}</div>;
    
    return (
      <div className="space-y-6">
        <div className="bg-red-900/20 border border-red-500 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-2">
            <ExclamationTriangleIcon className="w-5 h-5 text-red-400" />
            <h4 className="text-red-400 font-semibold">Critical Risk Alert</h4>
          </div>
          <p className="text-gray-300 text-sm">
            {highRiskEmployees.length} employees have risk scores ≥ 70 and require immediate attention.
          </p>
        </div>

        {highRiskEmployees.length === 0 ? (
          <div className="text-center py-8 text-gray-400">
            <ShieldExclamationIcon className="w-12 h-12 mx-auto mb-4 text-green-400" />
            <p>No high-risk employees found. Great job!</p>
          </div>
        ) : (
          <div className="bg-gray-800 rounded-lg overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-700">
              <h4 className="text-lg font-semibold text-white">High Risk Employees (Score ≥ 70)</h4>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-700">
                  <tr>
                    <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Employee</th>
                    <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Department</th>
                    <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Risk Score</th>
                    <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Last Assessment</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-700">
                  {highRiskEmployees.map((employee, index) => (
                    <tr key={index} className="hover:bg-gray-700">
                      <td className="px-6 py-4">
                        <div className="flex items-center">
                          <UserIcon className="w-5 h-5 text-gray-400 mr-3" />
                          <span className="text-white font-medium">{employee.name}</span>
                        </div>
                      </td>
                      <td className="px-6 py-4 text-gray-300">{employee.department}</td>
                      <td className="px-6 py-4">
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                          {Math.round(employee.current_risk_score)}/100
                        </span>
                      </td>
                      <td className="px-6 py-4 text-gray-300 text-sm">{employee.last_assessment || 'N/A'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    );
  };

  const renderDepartmentsTab = () => {
    if (loading) return <div className="text-center py-8 text-gray-400">Loading...</div>;
    if (error) return <div className="text-center py-8 text-red-400">{error}</div>;

    return (
      <div className="space-y-6">
        <div className="bg-gray-800 rounded-lg p-6">
          <h4 className="text-lg font-semibold text-white mb-4">Average Risk Score by Department</h4>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={departmentRiskData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="department" stroke="#9CA3AF" />
                <YAxis stroke="#9CA3AF" domain={[0, 100]} />
                <Tooltip 
                  content={({ active, payload, label }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="bg-gray-800 border border-gray-600 rounded p-2 shadow-lg">
                          <p className="text-gray-300 text-sm mb-1">{label}</p>
                          <p style={{ color: data.fill }} className="font-medium">
                            {`${data.avgRisk}/100 (${data.riskLevel} Risk)`}
                          </p>
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Bar 
                  dataKey="avgRisk" 
                  shape={(props) => {
                    const { fill, ...rest } = props;
                    return <rect {...rest} fill={props.payload.fill} />;
                  }}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-gray-800 rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-700">
            <h4 className="text-lg font-semibold text-white">Department Risk Summary</h4>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-700">
                <tr>
                  <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Department</th>
                  <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Employees</th>
                  <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Avg Risk Score</th>
                  <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Risk Level</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-700">
                {departmentRiskData.map((dept, index) => (
                  <tr key={index} className="hover:bg-gray-700">
                    <td className="px-6 py-4 text-white font-medium">{dept.department}</td>
                    <td className="px-6 py-4 text-gray-300">{dept.employeeCount}</td>
                    <td className="px-6 py-4">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        dept.avgRisk >= 70 ? 'bg-red-100 text-red-800' :
                        dept.avgRisk >= 40 ? 'bg-yellow-100 text-yellow-800' :
                        'bg-green-100 text-green-800'
                      }`}>
                        {dept.avgRisk}/100
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <span className={`text-sm font-medium ${
                        dept.avgRisk >= 70 ? 'text-red-400' :
                        dept.avgRisk >= 40 ? 'text-yellow-400' :
                        'text-green-400'
                      }`}>
                        {dept.avgRisk >= 70 ? 'High' : dept.avgRisk >= 40 ? 'Medium' : 'Low'}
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
  };

  const renderTrendsTab = () => {
    return (
      <div className="space-y-6">
        <div className="bg-gray-800 rounded-lg p-6">
          <div className="flex items-center justify-between mb-4">
            <h4 className="text-lg font-semibold text-white">Risk Score Trends</h4>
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
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={riskTrends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="month" stroke="#9CA3AF" />
                <YAxis stroke="#9CA3AF" />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                  labelStyle={{ color: '#F3F4F6' }}
                />
                <Line 
                  type="monotone" 
                  dataKey="avgRisk" 
                  stroke="#3B82F6" 
                  strokeWidth={3}
                  dot={{ fill: '#3B82F6', strokeWidth: 2, r: 4 }}
                  name="Average Risk Score" 
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-gray-800 rounded-lg p-4">
            <h5 className="text-gray-300 text-sm font-medium mb-2">Current Month Trend</h5>
            <div className="flex items-center space-x-2">
              <span className="text-2xl font-bold text-green-400">↓ 5%</span>
              <span className="text-gray-400 text-sm">Improving</span>
            </div>
          </div>
          <div className="bg-gray-800 rounded-lg p-4">
            <h5 className="text-gray-300 text-sm font-medium mb-2">High Risk Count</h5>
            <div className="flex items-center space-x-2">
              <span className="text-2xl font-bold text-white">{highRiskEmployees.length}</span>
              <span className="text-gray-400 text-sm">Employees</span>
            </div>
          </div>
          <div className="bg-gray-800 rounded-lg p-4">
            <h5 className="text-gray-300 text-sm font-medium mb-2">Risk Reduction Target</h5>
            <div className="flex items-center space-x-2">
              <span className="text-2xl font-bold text-blue-400">15%</span>
              <span className="text-gray-400 text-sm">Next Quarter</span>
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderRecommendationsTab = () => {
    const recommendations = [
      {
        priority: 'High',
        title: 'Immediate Training for High-Risk Users',
        description: `Schedule mandatory security training for ${highRiskEmployees.length} high-risk employees`,
        action: 'Assign Training Modules'
      },
      {
        priority: 'Medium',
        title: 'Department-Specific Training',
        description: 'Focus on departments with highest average risk scores',
        action: 'Create Custom Training'
      },
      {
        priority: 'Medium',
        title: 'Regular Risk Assessments',
        description: 'Implement monthly risk score evaluations',
        action: 'Schedule Assessments'
      },
      {
        priority: 'Low',
        title: 'Phishing Simulation Campaign',
        description: 'Run targeted phishing tests for medium-risk users',
        action: 'Launch Simulation'
      }
    ];

    return (
      <div className="space-y-4">
        {recommendations.map((rec, index) => (
          <div key={index} className="bg-gray-800 rounded-lg p-6">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center space-x-3 mb-2">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    rec.priority === 'High' ? 'bg-red-100 text-red-800' :
                    rec.priority === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-green-100 text-green-800'
                  }`}>
                    {rec.priority} Priority
                  </span>
                </div>
                <h4 className="text-white font-semibold mb-2">{rec.title}</h4>
                <p className="text-gray-300 text-sm mb-3">{rec.description}</p>
              </div>
              <button className="ml-4 px-4 py-2 bg-blue-600 text-white text-sm rounded-md hover:bg-blue-700 transition-colors">
                {rec.action}
              </button>
            </div>
          </div>
        ))}
      </div>
    );
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Risk Analysis Dashboard"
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
          {activeTab === 'high-risk' && renderHighRiskTab()}
          {activeTab === 'departments' && renderDepartmentsTab()}
          {activeTab === 'trends' && renderTrendsTab()}
          {activeTab === 'recommendations' && renderRecommendationsTab()}
        </div>
      </div>
    </Modal>
  );
};

export default RiskAnalysisModal;