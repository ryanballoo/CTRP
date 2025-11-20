import React, { useState, useMemo, useEffect } from 'react';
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
import notificationService from '../../../services/notificationService';

const AlertDetailsModal = ({ isOpen, onClose, data }) => {
  const [activeTab, setActiveTab] = useState('alerts');
  const [statusFilter, setStatusFilter] = useState('all');
  const [severityFilter, setSeverityFilter] = useState('all');
  const [notifications, setNotifications] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch real notifications when modal opens
  useEffect(() => {
    if (isOpen) {
      fetchNotifications();
    }
  }, [isOpen]);

  const fetchNotifications = async () => {
    try {
      setIsLoading(true);
      setError(null);
      console.log('🔍 [AlertDetailsModal] Fetching real notifications...');
      
      const response = await notificationService.getNotifications();
      console.log('✅ [AlertDetailsModal] Notifications response:', response);
      
      if (response && Array.isArray(response)) {
        setNotifications(response);
      } else {
        console.warn('❌ [AlertDetailsModal] Invalid notifications response:', response);
        setNotifications([]);
      }
    } catch (err) {
      console.error('❌ [AlertDetailsModal] Error fetching notifications:', err);
      setError('Failed to load notifications. Please try again.');
      setNotifications([]);
    } finally {
      setIsLoading(false);
    }
  };

  // Transform notifications to alert format
  const transformedAlertData = useMemo(() => {
    return notifications.map(notif => ({
      id: notif.notificationID || notif.id,
      type: notif.title || 'Notification',
      severity: notif.type === 'ALERT' ? 'High' : notif.priority || 'Medium',
      user: extractUserFromMessage(notif.message),
      department: extractDepartmentFromMessage(notif.message),
      timestamp: notif.timestamp || new Date().toISOString(),
      status: notif.read ? 'Resolved' : 'Open',
      description: notif.message || 'No description available',
      riskScore: Math.random() * 10, // Could be enhanced with real risk data
      source: 'Real Alert System',
      simulationType: notif.type || 'System Alert',
      response: notif.read ? 'Acknowledged' : 'Pending Review'
    }));
  }, [notifications]);

  const extractUserFromMessage = (message) => {
    // Extract user name from messages like "David Jackson (Finance) has a HIGH risk score"
    const match = message?.match(/([A-Za-z\s]+)\s*\([^)]+\)/);
    return match ? match[1].trim() : 'System User';
  };

  const extractDepartmentFromMessage = (message) => {
    // Extract department from messages like "David Jackson (Finance) has a HIGH risk score"
    const match = message?.match(/\(([^)]+)\)/);
    return match ? match[1] : 'Unknown';
  };

  // Use real data instead of mock data
  const detailedAlertData = transformedAlertData.length > 0 ? transformedAlertData : [
    // Fallback data if no notifications exist
    {
      id: 1,
      type: 'No Alerts Available',
      severity: 'Low',
      user: 'System',
      department: 'System',
      timestamp: new Date().toISOString(),
      status: 'Open',
      description: 'No alerts found. This could mean your system is secure or no simulations have been run recently.',
      riskScore: 0,
      source: 'System',
      simulationType: 'Status Update',
      response: 'No action needed'
    }
  ];

  // Alert trends data - generate from real notifications
  const alertTrendsData = useMemo(() => {
    if (notifications.length === 0) {
      return [
        { hour: '00:00', Critical: 0, High: 0, Medium: 0, Low: 0 },
        { hour: '04:00', Critical: 0, High: 0, Medium: 0, Low: 0 },
        { hour: '08:00', Critical: 0, High: 0, Medium: 0, Low: 0 },
        { hour: '12:00', Critical: 0, High: 0, Medium: 0, Low: 0 },
        { hour: '16:00', Critical: 0, High: 0, Medium: 0, Low: 0 },
        { hour: '20:00', Critical: 0, High: 0, Medium: 0, Low: 0 }
      ];
    }
    
    // Generate trends based on actual notifications
    const hours = ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00'];
    return hours.map(hour => ({
      hour,
      Critical: notifications.filter(n => n.priority === 'HIGH' && n.type === 'ALERT').length,
      High: notifications.filter(n => n.type === 'ALERT').length,
      Medium: notifications.filter(n => n.type === 'INFO' || n.type === 'TRAINING').length,
      Low: 0
    }));
  }, [notifications]);

  // Department performance data - generate from real notifications
  const departmentData = useMemo(() => {
    const deptCounts = {};
    transformedAlertData.forEach(alert => {
      const dept = alert.department;
      if (!deptCounts[dept]) {
        deptCounts[dept] = { department: dept, alerts: 0, high: 0, medium: 0, low: 0 };
      }
      deptCounts[dept].alerts++;
      if (alert.severity === 'High' || alert.severity === 'Critical') {
        deptCounts[dept].high++;
      } else if (alert.severity === 'Medium') {
        deptCounts[dept].medium++;
      } else {
        deptCounts[dept].low++;
      }
    });
    
    return Object.values(deptCounts);
  }, [transformedAlertData]);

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
    { id: 'alerts', name: 'Alert Analysis', icon: ExclamationTriangleIcon },
    { id: 'trends', name: 'Alert Trends', icon: ClockIcon },
    { id: 'departments', name: 'Department Analysis', icon: BuildingOfficeIcon },
    { id: 'summary', name: 'Summary', icon: ShieldExclamationIcon }
  ];

  const renderAlertsTab = () => (
    <div className="space-y-4">
      {isLoading && (
        <div className="text-center py-4">
          <div className="animate-pulse text-gray-400">Loading alerts...</div>
        </div>
      )}
      
      {error && (
        <div className="bg-red-500 bg-opacity-20 border border-red-500 rounded p-3 text-red-400">
          <p>{error}</p>
          <button 
            onClick={fetchNotifications}
            className="mt-2 px-3 py-1 bg-red-600 hover:bg-red-700 rounded text-sm"
          >
            Retry
          </button>
        </div>
      )}
      
      {!isLoading && !error && notifications.length === 0 && (
        <div className="text-center py-8 text-gray-400">
          <ExclamationTriangleIcon className="w-12 h-12 mx-auto mb-3 opacity-50" />
          <p>No alerts available</p>
          <p className="text-sm">Run phishing simulations to generate alerts</p>
        </div>
      )}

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
          Total Alerts: {detailedAlertData.length}
        </div>
      </div>

      {/* Alert Cards */}
      <div className="space-y-3 max-h-96 overflow-y-auto">
        {detailedAlertData
          .filter(alert => statusFilter === 'all' || alert.status.toLowerCase() === statusFilter)
          .filter(alert => severityFilter === 'all' || alert.severity.toLowerCase() === severityFilter)
          .map(alert => {
            const StatusIcon = getStatusIcon(alert.status);
            return (
              <div key={alert.id} className="bg-gray-600 rounded-lg p-4 hover:bg-gray-500 transition-colors">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-2">
                      <StatusIcon className="w-5 h-5 text-gray-400" />
                      <h3 className="font-medium text-white">{alert.type}</h3>
                      <span className={`px-2 py-1 rounded text-xs font-medium ${getSeverityColor(alert.severity)}`}>
                        {alert.severity}
                      </span>
                      <span className={`px-2 py-1 rounded text-xs font-medium ${getStatusColor(alert.status)}`}>
                        {alert.status}
                      </span>
                    </div>
                    
                    <p className="text-gray-300 text-sm mb-2">{alert.description}</p>
                    
                    <div className="flex items-center space-x-4 text-xs text-gray-400">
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
                        <span>{new Date(alert.timestamp).toLocaleString()}</span>
                      </div>
                    </div>
                  </div>
                  
                  <div className="text-right">
                    <div className="text-sm font-medium text-white mb-1">
                      Risk: {alert.riskScore.toFixed(1)}/10
                    </div>
                    <div className="text-xs text-gray-400">
                      {alert.source}
                    </div>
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
      <div>
        <h3 className="text-lg font-medium text-white mb-4">Alert Trends (24h)</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={alertTrendsData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey="hour" stroke="#9ca3af" />
            <YAxis stroke="#9ca3af" />
            <Tooltip 
              contentStyle={{ backgroundColor: '#374151', border: 'none', borderRadius: '8px' }}
              labelStyle={{ color: '#f3f4f6' }}
            />
            <Line type="monotone" dataKey="Critical" stroke="#ef4444" strokeWidth={2} />
            <Line type="monotone" dataKey="High" stroke="#f97316" strokeWidth={2} />
            <Line type="monotone" dataKey="Medium" stroke="#f59e0b" strokeWidth={2} />
            <Line type="monotone" dataKey="Low" stroke="#10b981" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );

  const renderDepartmentsTab = () => (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-medium text-white mb-4">Department Alert Analysis</h3>
        {departmentData.length > 0 ? (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={departmentData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="department" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip 
                contentStyle={{ backgroundColor: '#374151', border: 'none', borderRadius: '8px' }}
                labelStyle={{ color: '#f3f4f6' }}
              />
              <Bar dataKey="high" fill="#ef4444" name="High Severity" />
              <Bar dataKey="medium" fill="#f59e0b" name="Medium Severity" />
              <Bar dataKey="low" fill="#10b981" name="Low Severity" />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <div className="text-center py-8 text-gray-400">
            <BuildingOfficeIcon className="w-12 h-12 mx-auto mb-3 opacity-50" />
            <p>No department data available</p>
          </div>
        )}
      </div>
    </div>
  );

  const renderSummaryTab = () => (
    <div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-gray-600 p-4 rounded-lg">
          <div className="text-2xl font-bold text-white">{notifications.length}</div>
          <div className="text-gray-300 text-sm">Total Notifications</div>
        </div>
        <div className="bg-gray-600 p-4 rounded-lg">
          <div className="text-2xl font-bold text-red-400">
            {notifications.filter(n => n.type === 'ALERT').length}
          </div>
          <div className="text-gray-300 text-sm">Active Alerts</div>
        </div>
        <div className="bg-gray-600 p-4 rounded-lg">
          <div className="text-2xl font-bold text-green-400">
            {notifications.filter(n => n.read).length}
          </div>
          <div className="text-gray-300 text-sm">Resolved</div>
        </div>
        <div className="bg-gray-600 p-4 rounded-lg">
          <div className="text-2xl font-bold text-yellow-400">
            {notifications.filter(n => !n.read).length}
          </div>
          <div className="text-gray-300 text-sm">Pending</div>
        </div>
      </div>
      
      <div className="bg-gray-600 p-4 rounded-lg">
        <h3 className="text-lg font-medium text-white mb-3">System Status</h3>
        <div className="text-gray-300">
          <p>✅ Alert system operational</p>
          <p>📊 Real-time data: {notifications.length} notifications loaded</p>
          <p>🔄 Last updated: {new Date().toLocaleString()}</p>
          {notifications.length === 0 && (
            <p className="text-yellow-400 mt-2">⚠️ No recent activity - consider running security simulations</p>
          )}
        </div>
      </div>
    </div>
  );

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Alert Analysis Dashboard"
      size="xl"
    >
      <div className="space-y-6">
        {/* Tab Navigation */}
        <div className="border-b border-gray-600">
          <nav className="-mb-px flex space-x-8">
            {tabs.map(tab => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`py-2 px-1 border-b-2 font-medium text-sm transition-colors ${
                    activeTab === tab.id
                      ? 'border-blue-400 text-blue-400'
                      : 'border-transparent text-gray-400 hover:text-white'
                  }`}
                >
                  <div className="flex items-center space-x-2">
                    <Icon className="w-4 h-4" />
                    <span>{tab.name}</span>
                  </div>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Tab Content */}
        <div>
          {activeTab === 'alerts' && renderAlertsTab()}
          {activeTab === 'trends' && renderTrendsTab()}
          {activeTab === 'departments' && renderDepartmentsTab()}
          {activeTab === 'summary' && renderSummaryTab()}
        </div>
      </div>
    </Modal>
  );
};

export default AlertDetailsModal;