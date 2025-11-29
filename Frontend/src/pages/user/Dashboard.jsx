import React from "react";
import Sidebar from "../../components/user/Sidebar";
import NotificationWrapper from "../../components/common/NotificationWrapper";
import DashboardCharts from "../../components/user/DashboardCharts";
import RecentAlerts from "../../components/user/RecentAlerts";
import QuickLinks from "../../components/user/QuickLinks";

function UserDashboard() {
  return (
    <div className="flex min-h-screen bg-[#0a0f1c]">
      {/* Sidebar */}
      <Sidebar />
      <NotificationWrapper />

      {/* Main Content */}
      <div className="flex-1 p-6 ml-64">
        <div className="max-w-7xl mx-auto pb-8">
          <h1 className="text-3xl text-white font-bold mb-6">Training Progress Overview</h1>

          {/* Charts Section */}
          <DashboardCharts />

          {/* Alerts */}
          <RecentAlerts />

          {/* Quick Links */}
          <QuickLinks />
        </div>
      </div>
    </div>
  );
}

export default UserDashboard;
