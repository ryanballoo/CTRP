import React from "react";
import Sidebar from "../components/Sidebar";
import DashboardCharts from "../components/DashboardCharts";
import RecentAlerts from "../components/RecentAlerts";
import QuickLinks from "../components/QuickLinks";

function UserDashboard() {
  return (
    <div className="flex">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex-1 bg-[#111111] p-6">
        <h1 className="text-3xl text-white font-bold mb-6">Training Progress Overview</h1>

        {/* Charts Section */}
        <DashboardCharts />

        {/* Alerts */}
        <RecentAlerts />

        {/* Quick Links */}
        <QuickLinks />
      </div>
    </div>
  );
}

export default UserDashboard;
