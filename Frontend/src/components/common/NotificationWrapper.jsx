import React from 'react';
import NotificationBell from './NotificationBell';

const NotificationWrapper = () => {
  return (
    <div className="fixed top-4 right-4 z-50">
      <NotificationBell />
    </div>
  );
};

export default NotificationWrapper;