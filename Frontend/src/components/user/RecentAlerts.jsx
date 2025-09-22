import React from "react";

function RecentAlerts() {
  const alerts = [
    { id: 1, message: "Simulation failed | New module has been assigned." },
    { id: 2, message: "You have successfully completed the Spoofing Attack Module." },
  ];

  return (
    <div className="mt-8">
      <h2 className="text-white text-xl mb-4">Recent Alerts</h2>
      <div className="space-y-2">
        {alerts.map(alert => (
          <div
            key={alert.id}
            className="bg-gray-700 text-gray-200 p-3 rounded-lg shadow-md"
          >
            {alert.message}
          </div>
        ))}
      </div>
    </div>
  );
}

export default RecentAlerts;
