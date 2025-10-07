// Frontend/src/pages/user/Alerts.jsx
import React, { useState } from "react";
import NotificationItem from "../../components/user/NotificationItem";

function Alerts() {
  const [notifications, setNotifications] = useState([
    {
      id: 1,
      type: "alert",
      message: "Unusual login activity detected on your account.",
      time: "2 minutes ago",
      read: false,
    },
    {
      id: 2,
      type: "info",
      message: "New learning module available: Phishing Awareness.",
      time: "1 hour ago",
      read: false,
    },
    {
      id: 3,
      type: "success",
      message: "Your weekly progress increased by 15%. Keep it up!",
      time: "Yesterday",
      read: true,
    },
    {
      id: 4,
      type: "alert",
      message: "Simulation scheduled for tomorrow at 3 PM.",
      time: "2 days ago",
      read: true,
    },
  ]);

  const markAllAsRead = () => {
    const updated = notifications.map((n) => ({ ...n, read: true }));
    setNotifications(updated);
  };

  return (
    <div className="min-h-screen bg-[#111111] text-white p-6">
      <div className="max-w-7xl mx-auto pb-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-bold">Alerts</h1>
          <button
            onClick={markAllAsRead}
            className="bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded-lg text-sm transition"
          >
            Mark All as Read
          </button>
        </div>

        {/* Alerts List */}
        <div className="space-y-4">
          {notifications.map((notif) => (
            <NotificationItem
              key={notif.id}
              type={notif.type}
              message={notif.message}
              time={notif.time}
              read={notif.read}
            />
          ))}
        </div>
      </div>
    </div>
  );
}

export default Alerts;
