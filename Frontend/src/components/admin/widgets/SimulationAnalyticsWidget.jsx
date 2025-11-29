import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

const SimulationAnalyticsWidget = () => {
  const [simulationData, setSimulationData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchSimulationData();
  }, []);

  const fetchSimulationData = async () => {
    try {
      setIsLoading(true);
      setSimulationData({
        total_created: 47,
        emails_sent: 32,
        clicked_links: 8,
        pending_approval: 7,
        click_rate: 0.25,
        weekly_data: [
          { week: 'W1', sent: 5, clicked: 2 },
          { week: 'W2', sent: 8, clicked: 1 },
          { week: 'W3', sent: 12, clicked: 3 },
          { week: 'W4', sent: 7, clicked: 2 }
        ]
      });
    } catch (err) {
      console.error('Failed to load simulation data');
    } finally {
      setIsLoading(false);
    }
  };

  const handleViewDetails = () => {
    navigate('/admin/simulations');
  };

  if (isLoading) {
    return (
      <div className="bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-6 rounded-xl border border-slate-700/50">
        <div className="animate-spin w-8 h-8 border-2 border-red-500 border-t-transparent rounded-full mx-auto"></div>
      </div>
    );
  }

  return (
    <div 
      className="bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-6 rounded-xl cursor-pointer hover:shadow-2xl hover:shadow-red-500/10 transition-all duration-300 group border border-slate-700/50"
      onClick={handleViewDetails}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-red-500/20 rounded-lg">
            <svg className="w-6 h-6 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
            </svg>
          </div>
          <div>
            <h3 className="text-xl font-bold text-white">Phishing Campaigns</h3>
            <p className="text-sm text-gray-400">Email security testing</p>
          </div>
        </div>
        <svg className="w-5 h-5 text-gray-400 group-hover:text-red-400 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
        </svg>
      </div>

      {simulationData && (
        <div className="space-y-6">
          {/* Key Metrics */}
          <div className="grid grid-cols-2 gap-4">
            <div className="bg-slate-800/50 rounded-lg p-4 border border-slate-600/30">
              <div className="text-2xl font-bold text-blue-400">{simulationData.total_created}</div>
              <div className="text-xs text-gray-400">Total Created</div>
            </div>
            <div className="bg-slate-800/50 rounded-lg p-4 border border-slate-600/30">
              <div className="text-2xl font-bold text-red-400">{simulationData.emails_sent}</div>
              <div className="text-xs text-gray-400">Emails Sent</div>
            </div>
          </div>

          {/* Click Rate Visualization */}
          <div className="bg-slate-800/30 rounded-lg p-4 border border-slate-600/20">
            <h4 className="text-sm font-semibold text-gray-300 mb-4">Click Rate Analysis</h4>
            
            <div className="flex justify-between text-xs mb-2">
              <span className="text-gray-400">Employee Click Rate</span>
              <span className="text-red-400">{(simulationData.click_rate * 100).toFixed(0)}%</span>
            </div>
            <div className="w-full bg-slate-700 rounded-full h-3">
              <div 
                className="bg-red-500 h-3 rounded-full transition-all duration-1000"
                style={{ width: `${simulationData.click_rate * 100}%` }}
              ></div>
            </div>
            <div className="text-xs text-gray-500 mt-2">
              {simulationData.clicked_links} out of {simulationData.emails_sent} recipients clicked malicious links
            </div>
          </div>

          {/* Weekly Trend Chart */}
          <div className="bg-slate-800/30 rounded-lg p-4 border border-slate-600/20">
            <h4 className="text-sm font-semibold text-gray-300 mb-4">Weekly Trend</h4>
            <div className="flex items-end justify-between h-20 space-x-2">
              {simulationData.weekly_data.map((week, index) => {
                const maxValue = Math.max(...simulationData.weekly_data.map(w => w.sent));
                const height = (week.sent / maxValue) * 100;
                
                return (
                  <div key={week.week} className="flex-1 flex flex-col items-center">
                    <div className="w-full flex flex-col items-center space-y-1">
                      {/* Sent bar */}
                      <div 
                        className="w-full bg-blue-500 rounded-t transition-all duration-1000 delay-200"
                        style={{ height: `${height}%`, minHeight: '4px' }}
                      ></div>
                      {/* Clicked indicator */}
                      {week.clicked > 0 && (
                        <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                      )}
                    </div>
                    <span className="text-xs text-gray-400 mt-2">{week.week}</span>
                  </div>
                );
              })}
            </div>
            <div className="flex justify-center space-x-4 mt-3 text-xs">
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-blue-500 rounded"></div>
                <span className="text-gray-400">Sent</span>
              </div>
              <div className="flex items-center space-x-1">
                <div className="w-2 h-2 bg-red-500 rounded-full"></div>
                <span className="text-gray-400">Clicked</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SimulationAnalyticsWidget;