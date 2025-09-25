import React from "react";
import { Link, useLocation } from "react-router-dom";
import logo from "../../assets/logo.png";
import { Bell } from "lucide-react";

function Sidebar() {
  const location = useLocation();
  
  return (
    <div className="h-screen w-64 bg-[#1a1a1a] text-white flex flex-col p-4 shadow-lg">
      {/* Logo */}
      <div className="flex items-center space-x-3 mb-8">
        <img src={logo} alt="CyberNest Logo" className="h-10 w-10" />
        <h1 className="text-xl font-semibold">CyberNest Academy</h1>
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
          className={`block py-2 px-3 rounded transition ${
            location.pathname === '/alerts' 
              ? 'bg-blue-600' 
              : 'hover:bg-blue-600'
          }`}
        >
          Alerts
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
          {/* Notifications - NEW */}
        <Link 
          to="/notifications" 
          className={`flex items-center space-x-2 py-2 px-3 rounded transition ${
            location.pathname === '/notifications' 
              ? 'bg-blue-600' 
              : 'hover:bg-blue-600'
          }`}
        >
          <Bell size={18} />
          <span>Notifications</span>
        </Link>



      </nav>
    </div>
  );
}

export default Sidebar;
