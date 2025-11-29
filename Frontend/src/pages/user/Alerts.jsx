// Frontend/src/pages/user/Alerts.jsx
import React, { useState, useEffect } from "react";
import NotificationItem from "../../components/user/NotificationItem";
import Sidebar from "../../components/user/Sidebar";
import NotificationWrapper from "../../components/common/NotificationWrapper";
import notificationService from "../../services/notificationService";

function Alerts() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);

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

  const markAllAsRead = async () => {
    try {
      await notificationService.markAllAsRead();
      fetchNotifications();
    } catch (error) {
      console.error('Failed to mark all as read:', error);
    }
  };



  return (
    <div className="flex min-h-screen bg-[#0a0f1c]">
      <Sidebar />
      <NotificationWrapper />
      <div className="flex-1 p-6 ml-64">
        <div className="max-w-7xl mx-auto pb-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-4">Alerts</h1>
          <p className="text-gray-400 text-lg">
            Stay informed about security alerts and system notifications
          </p>
        </div>
        
        <div className="flex justify-end mb-6">
          <button
            onClick={markAllAsRead}
            className="bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded-lg text-sm transition"
          >
            Mark All as Read
          </button>
        </div>

        {/* Loading */}
        {loading && (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
          </div>
        )}

        {/* Alerts List */}
        {!loading && (
          <div className="space-y-4">
            {notifications.length === 0 ? (
              <div className="text-center py-12">
                <h3 className="text-xl font-semibold text-white mb-2">No Alerts</h3>
                <p className="text-gray-400">You're all caught up!</p>
              </div>
            ) : (
              notifications.map((notif) => (
                <div
                  key={notif.notificationID}
                  className={`p-4 rounded-lg transition-all duration-200 border ${
                    notif.read
                      ? "bg-gradient-to-r from-slate-900 to-slate-950 border-slate-600/20 hover:from-slate-800 hover:to-slate-900"
                      : "bg-gradient-to-r from-blue-900/20 to-slate-950 border-blue-600 hover:from-blue-800/20 hover:to-slate-900"
                  }`}
                >
                  <div className="flex items-start">
                    <div className="mr-3">
                      {notif.type === 'TRAINING' ? '🎓' : '🚨'}
                    </div>
                    <div 
                      className="flex-1 cursor-pointer"
                      onClick={async () => {
                        // Mark as read
                        try {
                          await notificationService.markAsRead(notif.notificationID);
                          fetchNotifications();
                        } catch (error) {
                          console.error('Failed to mark as read:', error);
                        }
                        
                        // Redirect to module if training notification
                        if (notif.type === 'TRAINING' && notif.metadata?.moduleId) {
                          window.location.href = `/modules/${notif.metadata.moduleId}`;
                        }
                      }}
                    >
                      <p className="text-white text-sm font-medium">{notif.title}</p>
                      <p className="text-gray-300 text-sm mt-1">{notif.message}</p>
                      <span className="text-xs text-gray-500">{new Date(notif.timestamp).toLocaleString()}</span>
                    </div>
                    <div className="flex flex-col items-center space-y-2 ml-3">
                      {!notif.read && (
                        <button
                          onClick={async (e) => {
                            e.stopPropagation();
                            try {
                              await notificationService.markAsRead(notif.notificationID);
                              fetchNotifications();
                            } catch (error) {
                              console.error('Failed to mark as read:', error);
                            }
                          }}
                          className="text-xs text-blue-400 hover:text-blue-300 px-2 py-1 rounded border border-blue-400 hover:border-blue-300"
                        >
                          Mark read
                        </button>
                      )}
                      {!notif.read && <span className="w-2 h-2 rounded-full bg-blue-500"></span>}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        )}
        </div>
      </div>
    </div>
  );
}

export default Alerts;
