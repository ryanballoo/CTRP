import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import notificationService from "../../services/notificationService";

function RecentAlerts() {
  const navigate = useNavigate();
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchRecentAlerts();
  }, []);

  const fetchRecentAlerts = async () => {
    try {
      const response = await notificationService.getNotifications();
      if (response.success) {
        setAlerts(response.notifications.slice(0, 3)); // Show only 3 recent alerts
      }
    } catch (error) {
      console.error('Failed to fetch alerts:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAlertClick = (alertId) => {
    navigate('/alerts');
  };

  const handleViewAllClick = () => {
    navigate('/alerts');
  };

  return (
    <div className="mt-8">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-white text-xl">Recent Alerts</h2>
        <button
          onClick={handleViewAllClick}
          className="text-blue-400 hover:text-blue-300 text-sm transition-colors"
        >
          View All →
        </button>
      </div>
      <div className="space-y-3">
        {loading ? (
          <div className="flex items-center justify-center py-8">
            <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-white"></div>
          </div>
        ) : alerts.length === 0 ? (
          <div className="text-center py-8">
            <p className="text-gray-400">No recent alerts</p>
          </div>
        ) : (
          alerts.map(alert => (
            <div
              key={alert.notificationID}
              onClick={() => handleAlertClick(alert.notificationID)}
              className="bg-gradient-to-r from-slate-900 to-slate-950 p-4 rounded-lg border border-slate-600/20 hover:from-slate-800 hover:to-slate-900 transition-all duration-200 cursor-pointer group"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className={`w-2 h-2 rounded-full ${!alert.read ? 'bg-orange-400 animate-pulse' : 'bg-gray-500'}`}></div>
                  <span className="text-gray-200 group-hover:text-white transition-colors">{alert.message}</span>
                </div>
                <div className="text-xs text-gray-400">{new Date(alert.timestamp).toLocaleDateString()}</div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default RecentAlerts;
