import React from "react";
import logo from "../assets/logo.png";

function Sidebar() {
  return (
    <div className="h-screen w-64 bg-[#1a1a1a] text-white flex flex-col p-4 shadow-lg">
      {/* Logo */}
      <div className="flex items-center space-x-3 mb-8">
        <img src={logo} alt="CyberNest Logo" className="h-10 w-10" />
        <h1 className="text-xl font-semibold">CyberNest Academy</h1>
      </div>

      {/* Navigation Links */}
      <nav className="space-y-4">
        <a href="/dashboard" className="block py-2 px-3 rounded hover:bg-blue-600 transition">
          Dashboard
        </a>
        <a href="/modules" className="block py-2 px-3 rounded hover:bg-blue-600 transition">
          Training Modules
        </a>
        <a href="/risk-score" className="block py-2 px-3 rounded hover:bg-blue-600 transition">
          Risk Score
        </a>
        <a href="/alerts" className="block py-2 px-3 rounded hover:bg-blue-600 transition">
          Alerts
        </a>
        <a href="/settings" className="block py-2 px-3 rounded hover:bg-blue-600 transition">
          Settings
        </a>
      </nav>
    </div>
  );
}

export default Sidebar;
