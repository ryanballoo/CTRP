import React from "react";

function RecentAlerts() {
  const alerts = [
    { id: 1, message: "Simulation failed | New module has been assigned." },
    { id: 2, message: "You have successfully completed the Spoofing Attack Module." },
  ];

  return (
    <div className="mt-8">
      <h2 className="text-white text-xl mb-4">Recent Alerts</h2>
      <div className="space-y-3">
        {alerts.map(alert => (
          <div
            key={alert.id}
            className="bg-gradient-to-r from-slate-900 to-slate-950 p-4 rounded-lg border border-slate-600/20 hover:from-slate-800 hover:to-slate-900 transition-all duration-200 cursor-pointer group"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className="w-2 h-2 bg-orange-400 rounded-full animate-pulse"></div>
                <span className="text-gray-200 group-hover:text-white transition-colors">{alert.message}</span>
              </div>
              <div className="text-xs text-gray-400">2h ago</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default RecentAlerts;
