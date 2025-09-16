import React, { useState, useMemo } from 'react';
import Modal from '../../common/Modal';
import { 
  ExclamationTriangleIcon,
  ClockIcon,
  UserIcon,
  BuildingOfficeIcon,
  ShieldExclamationIcon,
  EyeIcon,
  CheckCircleIcon,
  XCircleIcon
} from '@heroicons/react/24/outline';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, ScatterChart, Scatter } from 'recharts';

const AlertDetailsModal = ({ isOpen, onClose, data }) => {
  const [activeTab, setActiveTab] = useState('alerts');
  const [statusFilter, setStatusFilter] = useState('all');
  const [severityFilter, setSeverityFilter] = useState('all');

  // Sample detailed simulation alert data
  const detailedAlertData = useMemo(() => [
    { 
      id: 1, 
      type: 'Phishing Simulation Failed', 
      severity: 'High', 
      user: 'John Doe', 
      department: 'Finance', 
      timestamp: '2024-09-15 14:32:15', 
      status: 'Open',
      description: 'User clicked on malicious link in phishing simulation email',
      riskScore: 7.2,
      source: 'Email Simulation',
      simulationType: 'Phishing Email',
      response: 'Clicked suspicious link'
    },
    { 
      id: 2, 
      type: 'Unusual Simulation Response', 
      severity: 'Medium', 
      user: 'Sarah Wilson', 
      department: 'HR', 
      timestamp: '2024-09-15 13:45:22', 
      status: 'Investigating',
      description: 'User provided sensitive information in social engineering simulation',
      riskScore: 5.8,
      source: 'Voice Simulation',
      simulationType: 'Vishing Call',
      response: 'Shared personal details'
    },
    { 
      id: 3, 
      type: 'SMS Phishing Failed', 
      severity: 'Critical', 
      user: 'Mike Johnson', 
      department: 'IT', 
      timestamp: '2024-09-15 12:15:30', 
      status: 'Resolved',
      description: 'User downloaded malicious attachment from SMS simulation',
      riskScore: 9.1,
      source: 'SMS Simulation',
      simulationType: 'Smishing',
      response: 'Downloaded malware'
    },
    { 
      id: 4, 
      type: 'Suspicious Password Entry', 
      severity: 'Low', 
      user: 'Emma Davis', 
      department: 'Marketing', 
      timestamp: '2024-09-15 11:22:18', 
      status: 'Open',
      description: 'User entered credentials on fake login page simulation',
      riskScore: 3.4,
      source: 'Web Simulation',
      simulationType: 'Credential Harvesting',
      response: 'Entered login details'
    },
    { 
      id: 5, 
      type: 'USB Baiting Success', 
      severity: 'High', 
      user: 'David Brown', 
      department: 'Sales', 
      timestamp: '2024-09-15 10:08:45', 
      status: 'Contained',
      description: 'User inserted unknown USB device during physical security simulation',
      riskScore: 8.3,
      source: 'Physical Simulation',
      simulationType: 'USB Drop Attack',
      response: 'Inserted USB device'
    },
    { 
      id: 6, 
      type: 'Social Engineering Response', 
      severity: 'Medium', 
      user: 'Lisa Anderson', 
      department: 'Operations', 
      timestamp: '2024-09-15 09:55:12', 
      status: 'Open',
      description: 'User provided company information to simulated attacker call',
      riskScore: 4.7,
      source: 'Phone Simulation',
      simulationType: 'Social Engineering',
      response: 'Shared company details'
    }
  ], []);

  // Alert trends data (mock historical data)
  const alertTrendsData = [
    { hour: '00:00', Critical: 0, High: 1, Medium: 2, Low: 3 },
    { hour: '04:00', Critical: 0, High: 0, Medium: 1, Low: 2 },
    { hour: '08:00', Critical: 1, High: 2, Medium: 4, Low: 5 },
    { hour: '12:00', Critical: 2, High: 3, Medium: 6, Low: 4 },
    { hour: '16:00', Critical: 1, High: 4, Medium: 3, Low: 2 },
    { hour: '20:00', Critical: 0, High: 2, Medium: 2, Low: 1 }
  ];

  // Department alert distribution
  const departmentAlertData = [
    { department: 'IT', alerts: 12, avgSeverity: 6.2 },
    { department: 'Finance', alerts: 8, avgSeverity: 7.1 },
    { department: 'HR', alerts: 6, avgSeverity: 4.8 },
    { department: 'Sales', alerts: 9, avgSeverity: 5.5 },
    { department: 'Marketing', alerts: 4, avgSeverity: 3.9 },
    { department: 'Operations', alerts: 7, avgSeverity: 5.2 }
  ];

  // Risk vs Time scatter data
  const riskTimeData = detailedAlertData.map(alert => ({
    time: new Date(alert.timestamp).getHours(),
    risk: alert.riskScore,
    severity: alert.severity,
    type: alert.type
  }));

  // Filter alerts
  const filteredAlerts = useMemo(() => {
    return detailedAlertData.filter(alert => {
      const statusMatch = statusFilter === 'all' || alert.status.toLowerCase() === statusFilter.toLowerCase();
      const severityMatch = severityFilter === 'all' || alert.severity.toLowerCase() === severityFilter.toLowerCase();
      return statusMatch && severityMatch;
    });
  }, [detailedAlertData, statusFilter, severityFilter]);

  const getSeverityColor = (severity) => {
    switch (severity.toLowerCase()) {
      case 'critical': return 'text-red-400 bg-red-500 bg-opacity-20';
      case 'high': return 'text-orange-400 bg-orange-500 bg-opacity-20';
      case 'medium': return 'text-yellow-400 bg-yellow-500 bg-opacity-20';
      case 'low': return 'text-green-400 bg-green-500 bg-opacity-20';
      default: return 'text-gray-400 bg-gray-500 bg-opacity-20';
    }
  };

  const getStatusColor = (status) => {
    switch (status.toLowerCase()) {
      case 'open': return 'text-red-400 bg-red-500 bg-opacity-20';
      case 'investigating': return 'text-yellow-400 bg-yellow-500 bg-opacity-20';
      case 'contained': return 'text-blue-400 bg-blue-500 bg-opacity-20';
      case 'resolved': return 'text-green-400 bg-green-500 bg-opacity-20';
      default: return 'text-gray-400 bg-gray-500 bg-opacity-20';
    }
  };

  const getStatusIcon = (status) => {
    switch (status.toLowerCase()) {
      case 'open': return XCircleIcon;
      case 'investigating': return EyeIcon;
      case 'contained': return ShieldExclamationIcon;
      case 'resolved': return CheckCircleIcon;
      default: return ClockIcon;
    }
  };

  const tabs = [
    { id: 'alerts', name: 'Simulation Results', icon: ExclamationTriangleIcon },
    { id: 'trends', name: 'Response Trends', icon: ClockIcon },
    { id: 'departments', name: 'Department Performance', icon: BuildingOfficeIcon },
    { id: 'analysis', name: 'Risk Analysis', icon: ShieldExclamationIcon }
  ];

  const renderAlertsTab = () => (
    <div className="space-y-4">
      {/* Filters */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-2 sm:space-y-0">
        <div className="flex items-center space-x-4">
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="bg-gray-700 border border-gray-600 rounded px-3 py-1 text-white text-sm"
          >
            <option value="all">All Statuses</option>
            <option value="open">Open</option>
            <option value="investigating">Investigating</option>
            <option value="contained">Contained</option>
            <option value="resolved">Resolved</option>
          </select>
          
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="bg-gray-700 border border-gray-600 rounded px-3 py-1 text-white text-sm"
          >
            <option value="all">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
        </div>
        
        <div className="text-sm text-gray-400">
          Showing {filteredAlerts.length} of {detailedAlertData.length} alerts
        </div>
      </div>

      {/* Alerts List */}
      <div className="space-y-3">
        {filteredAlerts.map(alert => {
          const StatusIcon = getStatusIcon(alert.status);
          return (
            <div key={alert.id} className="bg-gray-800 rounded-lg p-4 hover:bg-gray-700 transition-colors">
              <div className="flex items-start justify-between">
                <div className="flex-1 space-y-2">
                  <div className="flex items-center space-x-3">
                    <StatusIcon className="w-5 h-5 text-gray-400" />
                    <h4 className="text-white font-medium">{alert.type}</h4>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getSeverityColor(alert.severity)}`}>
                      {alert.severity}
                    </span>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(alert.status)}`}>
                      {alert.status}
                    </span>
                  </div>
                  
                  <p className="text-gray-300 text-sm">{alert.description}</p>
                  
                  <div className="flex items-center space-x-4 text-sm text-gray-400">
                    <div className="flex items-center space-x-1">
                      <UserIcon className="w-4 h-4" />
                      <span>{alert.user}</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <BuildingOfficeIcon className="w-4 h-4" />
                      <span>{alert.department}</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <ClockIcon className="w-4 h-4" />
                      <span>{alert.timestamp}</span>
                    </div>
                  </div>
                  
                  {/* Simulation-specific info */}
                  <div className="mt-2 text-sm text-gray-400">
                    <span className="font-medium text-gray-300">Simulation Type:</span> {alert.simulationType} • 
                    <span className="font-medium text-gray-300 ml-2">Response:</span> {alert.response}
                  </div>
                </div>
                
                <div className="ml-4 text-right">
                  <div className="text-sm text-gray-400">Risk Score</div>
                  <div className={`text-lg font-bold ${alert.riskScore >= 7 ? 'text-red-400' : alert.riskScore >= 5 ? 'text-yellow-400' : 'text-green-400'}`}>
                    {alert.riskScore}
                  </div>
                  <div className="text-xs text-gray-500">{alert.source}</div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );

  const renderTrendsTab = () => (
    <div className="space-y-6">
      <div className="bg-gray-800 rounded-lg p-6">
        <h4 className="text-lg font-semibold text-white mb-4">Alert Volume by Time of Day</h4>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={alertTrendsData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="hour" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                labelStyle={{ color: '#F3F4F6' }}
              />
              <Bar dataKey="Critical" stackId="alerts" fill="#DC2626" />
              <Bar dataKey="High" stackId="alerts" fill="#F59E0B" />
              <Bar dataKey="Medium" stackId="alerts" fill="#10B981" />
              <Bar dataKey="Low" stackId="alerts" fill="#3B82F6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-gray-800 rounded-lg p-6">
        <h4 className="text-lg font-semibold text-white mb-4">Alert Trend Over Time</h4>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={alertTrendsData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="hour" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                labelStyle={{ color: '#F3F4F6' }}
              />
              <Line type="monotone" dataKey="Critical" stroke="#DC2626" strokeWidth={2} />
              <Line type="monotone" dataKey="High" stroke="#F59E0B" strokeWidth={2} />
              <Line type="monotone" dataKey="Medium" stroke="#10B981" strokeWidth={2} />
              <Line type="monotone" dataKey="Low" stroke="#3B82F6" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );

  const renderDepartmentsTab = () => (
    <div className="space-y-6">
      <div className="bg-gray-800 rounded-lg p-6">
        <h4 className="text-lg font-semibold text-white mb-4">Alert Distribution by Department</h4>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={departmentAlertData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="department" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                labelStyle={{ color: '#F3F4F6' }}
              />
              <Bar dataKey="alerts" fill="#3B82F6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-gray-800 rounded-lg overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-700">
          <h4 className="text-lg font-semibold text-white">Department Alert Summary</h4>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-700">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Department</th>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Total Alerts</th>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Avg Severity</th>
                <th className="px-6 py-3 text-left text-sm font-medium text-gray-300">Risk Level</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-700">
              {departmentAlertData.map(dept => (
                <tr key={dept.department} className="hover:bg-gray-700">
                  <td className="px-6 py-4 text-white font-medium">{dept.department}</td>
                  <td className="px-6 py-4 text-gray-300">{dept.alerts}</td>
                  <td className="px-6 py-4 text-gray-300">{dept.avgSeverity}</td>
                  <td className="px-6 py-4">
                    <span className={`text-sm ${dept.avgSeverity >= 7 ? 'text-red-400' : dept.avgSeverity >= 5 ? 'text-yellow-400' : 'text-green-400'}`}>
                      {dept.avgSeverity >= 7 ? 'High Risk' : dept.avgSeverity >= 5 ? 'Medium Risk' : 'Low Risk'}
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

  const renderAnalysisTab = () => (
    <div className="space-y-6">
      <div className="bg-gray-800 rounded-lg p-6">
        <h4 className="text-lg font-semibold text-white mb-4">Risk Score vs Time Distribution</h4>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <ScatterChart data={riskTimeData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis 
                dataKey="time" 
                stroke="#9CA3AF" 
                domain={[0, 23]}
                tickFormatter={(value) => `${value}:00`}
              />
              <YAxis dataKey="risk" stroke="#9CA3AF" domain={[0, 10]} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                labelStyle={{ color: '#F3F4F6' }}
                formatter={(value, name) => [value, name === 'risk' ? 'Risk Score' : name]}
              />
              <Scatter dataKey="risk" fill="#3B82F6" />
            </ScatterChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <ExclamationTriangleIcon className="w-5 h-5 text-red-400" />
            <h4 className="text-sm font-medium text-gray-300">High Risk Alerts</h4>
          </div>
          <p className="text-2xl font-bold text-white mt-2">
            {detailedAlertData.filter(alert => alert.riskScore >= 7).length}
          </p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <ClockIcon className="w-5 h-5 text-yellow-400" />
            <h4 className="text-sm font-medium text-gray-300">Open Alerts</h4>
          </div>
          <p className="text-2xl font-bold text-white mt-2">
            {detailedAlertData.filter(alert => alert.status === 'Open').length}
          </p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="flex items-center space-x-2">
            <ShieldExclamationIcon className="w-5 h-5 text-blue-400" />
            <h4 className="text-sm font-medium text-gray-300">Avg Risk Score</h4>
          </div>
          <p className="text-2xl font-bold text-white mt-2">
            {(detailedAlertData.reduce((sum, alert) => sum + alert.riskScore, 0) / detailedAlertData.length).toFixed(1)}
          </p>
        </div>
      </div>
    </div>
  );

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Simulation Results Analysis"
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
          {activeTab === 'alerts' && renderAlertsTab()}
          {activeTab === 'trends' && renderTrendsTab()}
          {activeTab === 'departments' && renderDepartmentsTab()}
          {activeTab === 'analysis' && renderAnalysisTab()}
        </div>
      </div>
    </Modal>
  );
};

export default AlertDetailsModal;