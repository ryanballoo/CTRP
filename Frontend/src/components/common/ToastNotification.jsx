import React, { useState, useEffect } from 'react';
import { XMarkIcon } from '@heroicons/react/24/outline';

const ToastNotification = ({ notification, onClose }) => {
  const [isVisible, setIsVisible] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      handleClose();
    }, 5000); // Auto-close after 5 seconds

    return () => clearTimeout(timer);
  }, []);

  const handleClose = () => {
    setIsVisible(false);
    setTimeout(() => onClose(), 300); // Wait for animation
  };

  const getTypeStyles = (type) => {
    switch (type) {
      case 'TRAINING_ASSIGNMENT':
        return 'bg-blue-600 border-blue-500 text-white';
      case 'ALERT':
        return 'bg-red-600 border-red-500 text-white';
      case 'WARNING':
        return 'bg-yellow-600 border-yellow-500 text-white';
      default:
        return 'bg-gray-600 border-gray-500 text-white';
    }
  };

  const getIcon = (type) => {
    switch (type) {
      case 'TRAINING_ASSIGNMENT':
        return '🎓';
      case 'ALERT':
        return '🚨';
      case 'WARNING':
        return '⚠️';
      default:
        return '📢';
    }
  };

  return (
    <div
      className={`fixed top-4 right-4 z-50 max-w-sm w-full transform transition-all duration-300 ${
        isVisible ? 'translate-x-0 opacity-100' : 'translate-x-full opacity-0'
      }`}
    >
      <div className={`rounded-lg border-l-4 p-4 shadow-lg ${getTypeStyles(notification.type)}`}>
        <div className="flex items-start">
          <div className="flex-shrink-0">
            <span className="text-xl">{getIcon(notification.type)}</span>
          </div>
          <div className="ml-3 flex-1">
            <h3 className="text-sm font-medium">{notification.title}</h3>
            <p className="mt-1 text-sm opacity-90">{notification.message}</p>
            {notification.metadata?.moduleTitle && (
              <p className="mt-1 text-xs opacity-75">
                Module: {notification.metadata.moduleTitle}
              </p>
            )}
          </div>
          <div className="ml-4 flex-shrink-0">
            <button
              onClick={handleClose}
              className="inline-flex text-white hover:opacity-75 focus:outline-none"
            >
              <XMarkIcon className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ToastNotification;