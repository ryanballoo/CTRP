import React, { useState, useEffect } from 'react';
import Modal from '../../common/Modal';
import { 
  ShieldExclamationIcon,
  UserIcon,
  ChartBarIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { riskService } from '../../../services/riskService';

const RiskDetailsModal = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState('overview');
  const [riskData, setRiskData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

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

  const tabs = [
    { id: 'overview', name: 'Overview', icon: ChartBarIcon },
    { id: 'distribution', name: 'Risk Distribution', icon: ShieldExclamationIcon },
    { id: 'employees', name: 'High Risk Employees', icon: UserIcon },
    { id: 'recommendations', name: 'Recommendations', icon: ExclamationTriangleIcon }
  ];

  const renderOverviewTab = () => {
    if (loading) return <div className="text-center py-8 text-gray-400">Loading...</div>;
    if (error) return <div className="text-center py-8 text-red-400">{error}</div>;
    if (!riskData) return <div className="text-center py-8 text-gray-400">No data available</div>;

    return (
      <div className="space-y-6">
        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center space-x-2">
              <UserIcon className="w-5 h-5 text-blue-400" />
              <h4 className="text-sm font-medium text-gray-300">Total Employees</h4>
            </div>
            <p className="text-2xl font-bold text-white mt-2">{riskData.total_employees || 0}</p>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center space-x-2">
              <ShieldExclamationIcon className="w-5 h-5 text-yellow-400" />
              <h4 className="text-sm font-medium text-gray-300">Overall Risk Score</h4>
            </div>
            <p className="text-2xl font-bold text-white mt-2">
              {riskData.overall_risk_score || 0}/100
            </p>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center space-x-2">
              <ExclamationTriangleIcon className="w-5 h-5 text-red-400" />
              <h4 className="text-sm font-medium text-gray-300">High Risk Employees</h4>
            </div>
            <p className="text-2xl font-bold text-white mt-2">
              {riskData.risk_distribution?.high_count || 0}
            </p>
          </div>
        </div>

        {/* Risk Level Summary */}
        <div className="bg-gray-800 rounded-lg p-6">
          <h4 className="text-lg font-semibold text-white mb-4">Organization Risk Level</h4>
          <div className="flex items-center space-x-4">
            <div className={`px-4 py-2 rounded-full text-lg font-semibold ${
              riskData.overall_risk_level === 'High' ? 'bg-red-100 text-red-800' :
              riskData.overall_risk_level === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
              'bg-green-100 text-green-800'
            }`}>
              {riskData.overall_risk_level || 'Medium'}
            </div>
            <div className="text-gray-300">
              Based on {riskData.total_employees || 0} employee assessments
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderDistributionTab = () => {
    if (loading) return <div className="text-center py-8 text-gray-400">Loading...</div>;
    if (error) return <div className="text-center py-8 text-red-400">{error}</div>;
    if (!riskData?.risk_distribution) return <div className="text-center py-8 text-gray-400">No distribution data available</div>;

    const distribution = riskData.risk_distribution;
    const pieData = [
      { name: 'Low Risk', value: distribution.low_count || 0, color: '#10b981', percentage: distribution.low || 0 },
      { name: 'Medium Risk', value: distribution.medium_count || 0, color: '#f59e0b', percentage: distribution.medium || 0 },
      { name: 'High Risk', value: distribution.high_count || 0, color: '#ef4444', percentage: distribution.high || 0 }
    ].filter(item => item.value > 0);

    return (
      <div className="space-y-6">
        <div className="bg-gray-800 rounded-lg p-6">
          <h4 className="text-lg font-semibold text-white mb-4">Risk Distribution</h4>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={40}
                  outerRadius={80}
                  dataKey="value"
                  label={({ name, value, percentage }) => `${name}: ${value} (${percentage.toFixed(1)}%)`}
                  labelLine={false}
                >
                  {pieData.map((entry, index) => (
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
                    `${value} employees (${props.payload.percentage.toFixed(1)}%)`, 
                    props.payload.name
                  ]}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Distribution Stats */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-green-400 text-sm font-medium">Low Risk</p>
                <p className="text-2xl font-bold text-white">{distribution.low_count || 0}</p>
              </div>
              <div className="text-green-400 text-right">
                <p className="text-sm">{(distribution.low || 0).toFixed(1)}%</p>
              </div>
            </div>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-yellow-400 text-sm font-medium">Medium Risk</p>
                <p className="text-2xl font-bold text-white">{distribution.medium_count || 0}</p>
              </div>
              <div className="text-yellow-400 text-right">
                <p className="text-sm">{(distribution.medium || 0).toFixed(1)}%</p>
              </div>
            </div>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-red-400 text-sm font-medium">High Risk</p>
                <p className="text-2xl font-bold text-white">{distribution.high_count || 0}</p>
              </div>
              <div className="text-red-400 text-right">
                <p className="text-sm">{(distribution.high || 0).toFixed(1)}%</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderEmployeesTab = () => {
    if (loading) return <div className="text-center py-8 text-gray-400">Loading...</div>;
    if (error) return <div className="text-center py-8 text-red-400">{error}</div>;
    if (!riskData?.high_risk_employees?.length) {
      return <div className="text-center py-8 text-gray-400">No high-risk employees found</div>;
    }

    return (
      <div className="space-y-4">
        <div className="bg-gray-800 rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-700">
            <h4 className="text-lg font-semibold text-white">High Risk Employees</h4>
            <p className="text-gray-400 text-sm">Employees requiring immediate attention</p>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-700">
                <tr>
                  <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Employee</th>
                  <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Department</th>
                  <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Risk Score</th>
                  <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Risk Level</th>
                  <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Last Assessment</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-700">
                {riskData.high_risk_employees.map((employee, index) => (
                  <tr key={index} className="hover:bg-gray-700">
                    <td className="px-6 py-4">
                      <div className="flex items-center">
                        <UserIcon className="w-5 h-5 text-gray-400 mr-3" />
                        <div>
                          <p className="text-white font-medium">{employee.name || 'N/A'}</p>
                          <p className="text-gray-400 text-sm">{employee.email || 'N/A'}</p>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-gray-300">{employee.department || 'N/A'}</td>
                    <td className="px-6 py-4">
                      <span className="text-red-400 font-semibold">
                        {employee.risk_score || 0}/100
                      </span>
                    </td>
                    <td className="px-6 py-4">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                        {employee.risk_level || 'High'}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-gray-300 text-sm">
                      {employee.last_assessment ? new Date(employee.last_assessment).toLocaleDateString() : 'N/A'}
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

  const renderRecommendationsTab = () => {
    if (loading) return <div className="text-center py-8 text-gray-400">Loading...</div>;
    if (error) return <div className="text-center py-8 text-red-400">{error}</div>;
    if (!riskData?.recommendations?.length) {
      return <div className="text-center py-8 text-gray-400">No recommendations available</div>;
    }

    return (
      <div className="space-y-4">
        {riskData.recommendations.map((recommendation, index) => (
          <div key={index} className="bg-gray-800 rounded-lg p-6">
            <div className="flex items-start space-x-3">
              <ExclamationTriangleIcon className="w-6 h-6 text-yellow-400 mt-1 flex-shrink-0" />
              <div>
                <h4 className="text-white font-semibold mb-2">{recommendation.title || `Recommendation ${index + 1}`}</h4>
                <p className="text-gray-300 mb-3">{recommendation.description || recommendation}</p>
                {recommendation.priority && (
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    recommendation.priority === 'High' ? 'bg-red-100 text-red-800' :
                    recommendation.priority === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-green-100 text-green-800'
                  }`}>
                    {recommendation.priority} Priority
                  </span>
                )}
              </div>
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
      title="Risk Analysis Details"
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
          {activeTab === 'distribution' && renderDistributionTab()}
          {activeTab === 'employees' && renderEmployeesTab()}
          {activeTab === 'recommendations' && renderRecommendationsTab()}
        </div>
      </div>
    </Modal>
  );
};

export default RiskDetailsModal;