import React, { useState, useEffect } from 'react';
import ToastNotification from './ToastNotification';
import notificationService from '../../services/notificationService';

const NotificationManager = () => {
  const [toastNotifications, setToastNotifications] = useState([]);
  const [lastNotificationId, setLastNotificationId] = useState(null);

  useEffect(() => {
    // Check for new notifications every 10 seconds
    const interval = setInterval(checkForNewNotifications, 10000);
    checkForNewNotifications(); // Initial check
    return () => clearInterval(interval);
  }, []);

  const checkForNewNotifications = async () => {
    try {
      const response = await notificationService.getNotifications();
      if (response.success && response.notifications.length > 0) {
        const latestNotification = response.notifications[0];
        
        // Only show toast for new notifications
        if (latestNotification.notificationID !== lastNotificationId) {
          // Show toast for training assignments and high priority alerts
          if (latestNotification.type === 'TRAINING_ASSIGNMENT' || 
              latestNotification.priority === 'HIGH' ||
              latestNotification.type === 'ALERT') {
            
            setToastNotifications(prev => [
              ...prev,
              { ...latestNotification, id: Date.now() }
            ]);
            setLastNotificationId(latestNotification.notificationID);
          }
        }
      }
    } catch (error) {
      console.error('Failed to check for new notifications:', error);
    }
  };

  const removeToast = (id) => {
    setToastNotifications(prev => prev.filter(toast => toast.id !== id));
  };

  return (
    <div className="fixed top-0 right-0 z-50 space-y-2 p-4">
      {toastNotifications.map((notification, index) => (
        <div
          key={notification.id}
          style={{ top: `${index * 80}px` }}
          className="relative"
        >
          <ToastNotification
            notification={notification}
            onClose={() => removeToast(notification.id)}
          />
        </div>
      ))}
    </div>
  );
};

export default NotificationManager;