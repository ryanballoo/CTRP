import React from "react";
import { Link, useLocation } from "react-router-dom";
import logo from "../../../assets/logo.png";
import NotificationBell from "../../common/NotificationBell";

function AdminHeader() {
  const location = useLocation();

  return (
    <header className="bg-gradient-to-r from-slate-900 to-slate-800 h-16 px-6 flex items-center justify-between border-b border-slate-600/20">
      {/* Logo and Title */}
      <div className="flex items-center space-x-3">
        <img src={logo} alt="CyberNest Logo" className="h-8 w-8" />
        <h1 className="text-white text-xl font-normal">CyberNest Academy</h1>
      </div>

      {/* Navigation and Notifications */}
      <div className="flex items-center space-x-8">
        <nav className="flex items-center space-x-8">
          <Link
            to="/admin/dashboard"
            className={`text-lg transition-colors ${
              location.pathname === '/admin/dashboard'
                ? 'text-white'
                : 'text-gray-300 hover:text-white'
            }`}
          >
            Dashboard
          </Link>
          <Link
            to="/admin/phishing"
            className={`text-lg transition-colors ${
              location.pathname === '/admin/phishing'
                ? 'text-white'
                : 'text-gray-300 hover:text-white'
            }`}
          >
            AI Phishing
          </Link>
          <Link
            to="/admin/alerts"
            className={`text-lg transition-colors ${
              location.pathname === '/admin/alerts'
                ? 'text-white'
                : 'text-gray-300 hover:text-white'
            }`}
          >
            Alerts
          </Link>
          <Link
            to="/admin/settings"
            className={`text-lg transition-colors ${
              location.pathname === '/admin/settings'
                ? 'text-white'
                : 'text-gray-300 hover:text-white'
            }`}
          >
            Settings
          </Link>
        </nav>
        
        {/* Notification Bell */}
        <div className="text-white">
          <NotificationBell />
        </div>
      </div>
    </header>
  );
}

export default AdminHeader;