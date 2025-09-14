import React from "react";
import AdminLayout from "../../components/layout/AdminLayout";
import UserProgressWidget from "../../components/admin/widgets/UserProgressWidget";
import SystemAlertsWidget from "../../components/admin/widgets/SystemAlertsWidget";
import RiskScoresWidget from "../../components/admin/widgets/RiskScoresWidget";

function AdminDashboard() {
  return (
    <AdminLayout>
      <div className="max-w-7xl mx-auto">
        {/* Page Title */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white">Admin Dashboard</h1>
          <p className="text-gray-400 mt-2">Monitor system performance and user activity</p>
        </div>

        {/* Top Row: Main Widgets (User Progress, System Alerts, Risk Scores) */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
          <UserProgressWidget />
          <SystemAlertsWidget />
          <RiskScoresWidget />
        </div>

        {/* Highlighted Metrics Section */}
        <div className="bg-gray-700 p-6 rounded-lg mb-6">
          <h3 className="text-xl font-semibold text-white mb-6">Highlighted Metrics</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            
            {/* Active Users */}
            <div className="bg-blue-600 p-6 rounded-lg">
              <h4 className="text-lg font-semibold text-white mb-2">Active Users</h4>
              <p className="text-blue-100 text-sm mb-4">Number of users currently engaged in training modules.</p>
              <div className="text-3xl font-bold text-white">142</div>
            </div>

            {/* Recent Alerts */}
            <div className="bg-blue-600 p-6 rounded-lg">
              <h4 className="text-lg font-semibold text-white mb-2">Recent Alerts</h4>
              <p className="text-blue-100 text-sm mb-4">Count of new alerts generated in the last 24 hours.</p>
              <div className="text-3xl font-bold text-white">8</div>
            </div>

            {/* Overall Risk */}
            <div className="bg-blue-600 p-6 rounded-lg">
              <h4 className="text-lg font-semibold text-white mb-2">Overall Risk</h4>
              <p className="text-blue-100 text-sm mb-4">Current overall risk level based on user activities and alerts.</p>
              <div className="text-3xl font-bold text-white">6.2</div>
            </div>

          </div>
        </div>

        {/* Threat Simulation Section */}
        <div className="bg-gray-700 p-6 rounded-lg">
          <h3 className="text-xl font-semibold text-white mb-6">Threat Simulation</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            
            {/* Launch New Simulation */}
            <div className="bg-blue-600 p-6 rounded-lg">
              <h4 className="text-lg font-semibold text-white mb-2">Launch New Simulation</h4>
              <p className="text-blue-100 text-sm mb-4">Initiate simulations to test user responses and gather analytics for departments.</p>
              <button className="bg-blue-700 hover:bg-blue-800 text-white py-2 px-4 rounded text-sm transition-colors">
                Launch Simulation
              </button>
            </div>

            {/* Department Performance */}
            <div className="bg-blue-600 p-6 rounded-lg">
              <h4 className="text-lg font-semibold text-white mb-2">Department Performance</h4>
              <p className="text-blue-100 text-sm mb-4">Evaluate the simulation results to see how departments are performing.</p>
              <button className="bg-blue-700 hover:bg-blue-800 text-white py-2 px-4 rounded text-sm transition-colors">
                View Performance
              </button>
            </div>

            {/* Simulation History */}
            <div className="bg-blue-600 p-6 rounded-lg">
              <h4 className="text-lg font-semibold text-white mb-2">Simulation History</h4>
              <p className="text-blue-100 text-sm mb-4">Review past simulations and analyse user responses to improve strategies.</p>
              <button className="bg-blue-700 hover:bg-blue-800 text-white py-2 px-4 rounded text-sm transition-colors">
                View History
              </button>
            </div>

          </div>
        </div>
      </div>
    </AdminLayout>
  );
}

export default AdminDashboard;