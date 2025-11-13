import React from "react";
import { Link, useLocation } from "react-router-dom";
import logo from "../../assets/logo.png";
import { Bell } from "lucide-react";
import NotificationBell from "../common/NotificationBell";

function Sidebar() {
  const location = useLocation();
  
  return (
    <div className="fixed left-0 top-0 h-screen w-64 bg-[#1a1a1a] text-white flex flex-col p-4 shadow-lg z-40">
      {/* Logo and Notifications */}
      <div className="flex items-center justify-between mb-8">
        <div className="flex items-center space-x-3">
          <img src={logo} alt="CyberNest Logo" className="h-10 w-10" />
          <h1 className="text-xl font-semibold">CyberNest Academy</h1>
        </div>
        <NotificationBell />
      </div>

      {/* Navigation Links */}
      <nav className="space-y-4">
        <Link 
          to="/dashboard" 
          className={`block py-2 px-3 rounded transition ${
            location.pathname === '/dashboard' 
              ? 'bg-blue-600' 
              : 'hover:bg-blue-600'
          }`}
        >
          Dashboard
        </Link>
        <Link 
          to="/modules" 
          className={`block py-2 px-3 rounded transition ${
            location.pathname === '/modules' 
              ? 'bg-blue-600' 
              : 'hover:bg-blue-600'
          }`}
        >
          Training Modules
        </Link>
        <Link 
          to="/risk-score" 
          className={`block py-2 px-3 rounded transition ${
            location.pathname === '/risk-score' 
              ? 'bg-blue-600' 
              : 'hover:bg-blue-600'
          }`}
        >
          Risk Score
        </Link>
        <Link 
          to="/alerts" 
          className={`flex items-center space-x-2 py-2 px-3 rounded transition ${
            location.pathname === '/alerts' 
              ? 'bg-blue-600' 
              : 'hover:bg-blue-600'
          }`}
        >
          <Bell size={18} />
          <span>Alerts</span>
        </Link>
        <Link 
          to="/settings" 
          className={`block py-2 px-3 rounded transition ${
            location.pathname === '/settings' 
              ? 'bg-blue-600' 
              : 'hover:bg-blue-600'
          }`}
        >
          Settings
        </Link>
        
      </nav>
    </div>
  );
}

export default Sidebar;
