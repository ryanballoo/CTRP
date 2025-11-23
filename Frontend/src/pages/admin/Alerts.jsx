import React, { useState, useEffect } from 'react';
import AdminLayout from '../../components/layout/AdminLayout';
import notificationService from '../../services/notificationService';

const Alerts = () => {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchNotifications();
  }, []);

  const fetchNotifications = async () => {
    try {
      setLoading(true);
      const response = await notificationService.getNotifications();
      if (response.success) {
        setNotifications(response.notifications);
      }
    } catch (error) {
      console.error('Failed to fetch notifications:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleMarkAsRead = async (notificationId) => {
    try {
      await notificationService.markAsRead(notificationId);
      fetchNotifications(); // Refresh list
    } catch (error) {
      console.error('Failed to mark notification as read:', error);
    }
  };

  const handleMarkAllAsRead = async () => {
    try {
      await notificationService.markAllAsRead();
      fetchNotifications(); // Refresh list
    } catch (error) {
      console.error('Failed to mark all notifications as read:', error);
    }
  };

  const filteredNotifications = notifications.filter(notification => {
    if (filter === 'all') return true;
    if (filter === 'unread') return !notification.read;
    if (filter === 'read') return notification.read;
    return notification.type === filter;
  });

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'HIGH': return 'bg-gray-700';
      case 'MEDIUM': return 'bg-gray-700';
      case 'LOW': return 'bg-gray-700';
      default: return 'bg-gray-700';
    }
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case 'ALERT': return '🚨';
      case 'WARNING': return '⚠️';
      case 'employee_interaction': return '👤';
      case 'INFO': return 'ℹ️';
      default: return '📢';
    }
  };

  const formatDate = (timestamp) => {
    return new Date(timestamp).toLocaleString();
  };

  if (loading) {
    return (
      <AdminLayout>
        <div className="flex items-center justify-center h-64">
          <div className="text-white text-lg">Loading alerts...</div>
        </div>
      </AdminLayout>
    );
  }

  return (
    <AdminLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-white">Security Alerts</h1>
            <p className="text-gray-300 mt-2">Monitor and manage security notifications</p>
          </div>
          <div className="flex space-x-4">
            <button
              onClick={handleMarkAllAsRead}
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors"
            >
              Mark All Read
            </button>
            <button
              onClick={fetchNotifications}
              className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-lg transition-colors"
            >
              Refresh
            </button>
          </div>
        </div>

        {/* Filter Tabs */}
        <div className="bg-gray-800 rounded-lg p-4">
          <div className="flex space-x-4 flex-wrap">
            {['all', 'unread', 'read', 'ALERT', 'WARNING', 'employee_interaction'].map((filterType) => (
              <button
                key={filterType}
                onClick={() => setFilter(filterType)}
                className={`px-4 py-2 rounded-lg transition-colors mb-2 ${
                  filter === filterType
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                }`}
              >
                {filterType === 'employee_interaction' ? 'Employee Alerts' : 
                 filterType.charAt(0).toUpperCase() + filterType.slice(1)}
              </button>
            ))}
          </div>
        </div>

        {/* Statistics */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-white">{notifications.length}</div>
            <div className="text-gray-300">Total Alerts</div>
          </div>
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-orange-400">
              {notifications.filter(n => !n.read).length}
            </div>
            <div className="text-gray-300">Unread</div>
          </div>
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-orange-500">
              {notifications.filter(n => n.priority === 'HIGH').length}
            </div>
            <div className="text-gray-300">High Priority</div>
          </div>
          <div className="bg-gray-800 rounded-lg p-4">
            <div className="text-2xl font-bold text-yellow-500">
              {notifications.filter(n => n.priority === 'MEDIUM').length}
            </div>
            <div className="text-gray-300">Medium Priority</div>
          </div>
        </div>

        {/* Notifications List */}
        <div className="bg-gray-800 rounded-lg">
          <div className="p-4 border-b border-gray-700">
            <h2 className="text-xl font-semibold text-white">
              Alerts ({filteredNotifications.length})
            </h2>
          </div>
          
          <div className="divide-y divide-gray-700">
            {filteredNotifications.length === 0 ? (
              <div className="p-8 text-center text-gray-400">
                No alerts found for the selected filter.
              </div>
            ) : (
              filteredNotifications.map((notification) => (
                <div
                  key={notification.notificationID}
                  className={`p-4 ${getPriorityColor(notification.priority)} ${
                    !notification.read ? 'bg-gray-750' : 'bg-gray-800'
                  } hover:bg-gray-700 transition-colors`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-start space-x-3 flex-1">
                      <span className="text-2xl">{getTypeIcon(notification.type)}</span>
                      <div className="flex-1">
                        <div className="flex items-center space-x-2">
                          <h3 className="text-lg font-semibold text-white">
                            {notification.title}
                          </h3>
                          <span className={`px-2 py-1 text-xs rounded-full ${
                            notification.priority === 'HIGH' ? 'bg-orange-800 text-orange-100' :
                            notification.priority === 'MEDIUM' ? 'bg-yellow-800 text-yellow-100' :
                            'bg-blue-800 text-blue-100'
                          }`}>
                            {notification.priority}
                          </span>
                          <span className={`px-2 py-1 text-xs rounded-full ${
                            notification.type === 'ALERT' ? 'bg-orange-800 text-orange-100' :
                            notification.type === 'WARNING' ? 'bg-yellow-800 text-yellow-100' :
                            'bg-blue-800 text-blue-100'
                          }`}>
                            {notification.type}
                          </span>
                          {!notification.read && (
                            <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
                          )}
                        </div>
                        <p className="text-gray-300 mt-1">{notification.message}</p>
                        <div className="flex items-center space-x-4 mt-2 text-sm text-gray-400">
                          <span>{formatDate(notification.timestamp)}</span>
                          <span>ID: {notification.notificationID}</span>
                        </div>
                      </div>
                    </div>
                    <div className="flex space-x-2">
                      {!notification.read && (
                        <button
                          onClick={() => handleMarkAsRead(notification.notificationID)}
                          className="bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded text-sm transition-colors"
                        >
                          Mark Read
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </AdminLayout>
  );
};

export default Alerts;