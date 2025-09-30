import React from "react";
import Sidebar from "../../components/user/Sidebar";
import DashboardCharts from "../../components/user/DashboardCharts";
import RecentAlerts from "../../components/user/RecentAlerts";
import QuickLinks from "../../components/user/QuickLinks";

function UserDashboard() {
  return (
    <div className="flex">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content */}
      <div className="flex-1 bg-[#111111] p-6 ml-64">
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
