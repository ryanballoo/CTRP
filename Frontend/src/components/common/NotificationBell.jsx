import React, { useState, useEffect } from 'react';
import notificationService from '../../services/notificationService';

const NotificationBell = () => {
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [isOpen, setIsOpen] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchNotifications();
    // Poll for new notifications every 30 seconds
    const interval = setInterval(fetchNotifications, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchNotifications = async () => {
    try {
      console.log('🔔 Fetching notifications...');
      const response = await notificationService.getNotifications();
      console.log('🔔 API Response:', response);
      if (response.success) {
        console.log('🔔 Setting notifications:', response.notifications.length);
        setNotifications(response.notifications);
        setUnreadCount(response.unread_count);
      }
    } catch (error) {
      console.error('🔔 Failed to fetch notifications:', error);
    }
  };

  const handleMarkAsRead = async (notificationId) => {
    try {
      await notificationService.markAsRead(notificationId);
      fetchNotifications(); // Refresh notifications
    } catch (error) {
      console.error('Failed to mark notification as read:', error);
    }
  };

  const handleMarkAllAsRead = async () => {
    try {
      setLoading(true);
      await notificationService.markAllAsRead();
      fetchNotifications(); // Refresh notifications
    } catch (error) {
      console.error('Failed to mark all notifications as read:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteNotification = async (notificationId) => {
    try {
      await notificationService.deleteNotification(notificationId);
      fetchNotifications(); // Refresh notifications
    } catch (error) {
      console.error('Failed to delete notification:', error);
    }
  };

  const handleDeleteAll = async () => {
    try {
      setLoading(true);
      await notificationService.deleteAllNotifications();
      fetchNotifications(); // Refresh notifications
    } catch (error) {
      console.error('Failed to delete all notifications:', error);
    } finally {
      setLoading(false);
    }
  };

  const getPriorityColor = (priority, type) => {
    if (type === 'TRAINING' || type === 'TRAINING_ASSIGNMENT') {
      return 'text-blue-400 bg-blue-900';
    }
    switch (priority) {
      case 'HIGH': return 'text-red-400 bg-red-900';
      case 'MEDIUM': return 'text-yellow-400 bg-yellow-900';
      default: return 'text-blue-400 bg-blue-900';
    }
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case 'ALERT': return '🚨';
      case 'WARNING': return '⚠️';
      case 'employee_interaction': return '👤';
      case 'INFO': return 'ℹ️';
      case 'TRAINING': return '🎓';
      case 'TRAINING_ASSIGNMENT': return '🎓';
      default: return '📢';
    }
  };

  return (
    <div className="relative">
      {/* Bell Icon */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="relative p-2 text-white hover:text-gray-300 focus:outline-none bg-gray-800 rounded-full"
      >
        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} 
                d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
        </svg>
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
            {unreadCount > 99 ? '99+' : unreadCount}
          </span>
        )}
      </button>

      {/* Dropdown */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-80 bg-gray-800 rounded-lg shadow-lg border border-gray-700 z-50">
          <div className="p-4 border-b border-gray-700">
            <div className="flex justify-between items-center">
              <h3 className="text-lg font-semibold text-white">Notifications</h3>
              <div className="flex space-x-2">
                {unreadCount > 0 && (
                  <button
                    onClick={handleMarkAllAsRead}
                    disabled={loading}
                    className="text-sm text-blue-400 hover:text-blue-300 disabled:opacity-50"
                  >
                    {loading ? 'Marking...' : 'Mark all read'}
                  </button>
                )}
                {notifications.length > 0 && (
                  <button
                    onClick={handleDeleteAll}
                    disabled={loading}
                    className="text-sm text-red-400 hover:text-red-300 disabled:opacity-50"
                  >
                    {loading ? 'Deleting...' : 'Clear all'}
                  </button>
                )}
              </div>
            </div>
          </div>

          <div className="max-h-96 overflow-y-auto">
            {notifications.length === 0 ? (
              <div className="p-4 text-center text-gray-400">
                No notifications
              </div>
            ) : (
              notifications.map((notification) => (
                <div
                  key={notification.notificationID}
                  className={`p-4 border-b border-gray-700 hover:bg-gray-700 ${
                    !notification.read ? 'bg-gray-700' : ''
                  }`}
                >
                  <div className="flex items-start space-x-3">
                    <span className="text-lg">{getTypeIcon(notification.type)}</span>
                    <div 
                      className="flex-1 min-w-0 cursor-pointer"
                      onClick={async () => {
                        // Always mark as read first
                        await handleMarkAsRead(notification.notificationID);
                        
                        // Then handle redirection
                        if (notification.type === 'TRAINING' && notification.metadata?.moduleId) {
                          window.location.href = `/modules/${notification.metadata.moduleId}`;
                        }
                      }}
                    >
                      <div className="flex items-center justify-between">
                        <p className="text-sm font-medium text-white truncate">
                          {notification.title}
                        </p>
                        <span className={`px-2 py-1 text-xs rounded-full ${getPriorityColor(notification.priority, notification.type)}`}>
                          {notification.priority}
                        </span>
                      </div>
                      <p className="text-sm text-gray-300 mt-1">
                        {notification.message}
                      </p>
                      <p className="text-xs text-gray-500 mt-1">
                        {new Date(notification.timestamp).toLocaleString()}
                      </p>
                    </div>
                    <div className="flex flex-col items-center space-y-2">
                      {!notification.read && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleMarkAsRead(notification.notificationID);
                          }}
                          className="text-xs text-blue-400 hover:text-blue-300 px-2 py-1 rounded"
                        >
                          Mark read
                        </button>
                      )}
                      {notification.priority !== 'HIGH' && !['ALERT', 'WARNING'].includes(notification.type) && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            handleDeleteNotification(notification.notificationID);
                          }}
                          className="text-xs text-red-400 hover:text-red-300 px-2 py-1 rounded"
                          title="Delete notification"
                        >
                          ✕
                        </button>
                      )}
                      {!notification.read && (
                        <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default NotificationBell;