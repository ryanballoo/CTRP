import React from "react";
import AdminLayout from "../../components/layout/AdminLayout";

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
          
          {/* User Progress Widget */}
          <div className="bg-gray-700 p-6 rounded-lg">
            <h3 className="text-lg font-semibold text-white mb-4">User Progress</h3>
            <div className="text-gray-300">
              <p className="text-sm mb-4">Track the completion of training modules and overall progress of users.</p>
              {/* Placeholder for horizontal bar charts */}
              <div className="space-y-3">
                <div className="flex items-center">
                  <div className="w-full bg-gray-600 rounded-full h-3 mr-2">
                    <div className="bg-blue-500 h-3 rounded-full" style={{width: '75%'}}></div>
                  </div>
                </div>
                <div className="flex items-center">
                  <div className="w-full bg-gray-600 rounded-full h-3 mr-2">
                    <div className="bg-orange-500 h-3 rounded-full" style={{width: '60%'}}></div>
                  </div>
                </div>
                <div className="flex items-center">
                  <div className="w-full bg-gray-600 rounded-full h-3 mr-2">
                    <div className="bg-blue-500 h-3 rounded-full" style={{width: '45%'}}></div>
                  </div>
                </div>
                <div className="flex items-center">
                  <div className="w-full bg-gray-600 rounded-full h-3 mr-2">
                    <div className="bg-orange-500 h-3 rounded-full" style={{width: '30%'}}></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* System Alerts Widget */}
          <div className="bg-gray-700 p-6 rounded-lg">
            <h3 className="text-lg font-semibold text-white mb-4">System Alerts</h3>
            <div className="text-gray-300">
              <p className="text-sm mb-4">Monitor and respond to alerts related to simulation and user activities.</p>
              {/* Placeholder for scatter plot and status bars */}
              <div className="h-32 bg-gray-600 rounded-lg flex items-center justify-center mb-4">
                <div className="grid grid-cols-8 gap-1 h-16 w-32">
                  {Array.from({length: 32}).map((_, i) => (
                    <div key={i} className={`w-1 h-1 rounded-full ${Math.random() > 0.7 ? 'bg-blue-400' : 'bg-gray-500'}`}></div>
                  ))}
                </div>
              </div>
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                <div className="w-2 h-2 bg-yellow-500 rounded-full"></div>
                <div className="w-2 h-2 bg-red-500 rounded-full"></div>
              </div>
            </div>
          </div>

          {/* Risk Scores Widget */}
          <div className="bg-gray-700 p-6 rounded-lg">
            <h3 className="text-lg font-semibold text-white mb-4">Risk Scores</h3>
            <div className="text-gray-300">
              <p className="text-sm mb-4">Assess total risk scores and identify high-risk users to take preventive measures.</p>
              {/* Placeholder for pie chart */}
              <div className="flex justify-center mb-4">
                <div className="w-24 h-24 rounded-full border-8 border-blue-500 relative">
                  <div className="absolute top-0 right-0 w-12 h-12 bg-orange-500 rounded-full transform translate-x-2 -translate-y-2"></div>
                </div>
              </div>
            </div>
          </div>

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