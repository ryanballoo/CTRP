// Frontend/src/components/NotificationItem.jsx
import React from "react";
import { Bell, AlertTriangle, CheckCircle, Info } from "lucide-react";

function NotificationItem({ type, message, time, read }) {
  const getIcon = () => {
    switch (type) {
      case "alert":
        return <AlertTriangle className="text-red-400" size={20} />;
      case "success":
        return <CheckCircle className="text-green-400" size={20} />;
      case "info":
        return <Info className="text-blue-400" size={20} />;
      default:
        return <Bell className="text-gray-400" size={20} />;
    }
  };

  return (
    <div
      className={`flex items-start p-4 rounded-lg transition-all duration-200 border 
      ${
        read
          ? "bg-[#1a1a1a] border-gray-700 hover:bg-[#222222]"
          : "bg-[#111111] border-blue-600 hover:bg-[#1a1a1a]"
      }`}
    >
      {/* Icon */}
      <div className="mr-3">{getIcon()}</div>

      {/* Content */}
      <div className="flex-1">
        <p className="text-white text-sm">{message}</p>
        <span className="text-xs text-gray-500">{time}</span>
      </div>

      {/* Unread Dot */}
      {!read && <span className="w-2 h-2 rounded-full bg-blue-500 ml-3"></span>}
    </div>
  );
}

export default NotificationItem;
