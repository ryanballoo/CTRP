import React from 'react';
import { EyeIcon } from '@heroicons/react/24/outline';

const SystemAlertsWidget = ({ data, loading, onViewDetails }) => {
  // Mock data for simulation alerts visualization
  const generateSimulationDots = () => {
    const dots = [];
    for (let i = 0; i < 35; i++) {
      const alertType = Math.random();
      let color = '#6b7280'; // Default gray for no alert
      
      if (alertType > 0.85) color = '#ef4444'; // Red for failed simulations
      else if (alertType > 0.70) color = '#f97316'; // Orange for suspicious interactions
      else if (alertType > 0.55) color = '#f59e0b'; // Yellow for partial failures
      else if (alertType > 0.40) color = '#0ea5e9'; // Blue for successful but flagged
      
      dots.push({
        id: i,
        x: Math.random() * 90 + 5, // 5-95% to stay within bounds
        y: Math.random() * 70 + 15, // 15-85% to stay within bounds
        color: color,
        type: alertType > 0.85 ? 'Failed Simulation' : 
              alertType > 0.70 ? 'Suspicious Interaction' : 
              alertType > 0.55 ? 'Partial Failure' : 
              alertType > 0.40 ? 'Flagged Response' : 'Normal'
      });
    }
    return dots;
  };

  const dots = generateSimulationDots();

  // Simulation alert status bars
  const simulationAlertBars = [
    { color: '#ef4444', width: '25%', label: 'Failed', count: 8 },
    { color: '#f97316', width: '40%', label: 'Suspicious', count: 12 },
    { color: '#f59e0b', width: '30%', label: 'Flagged', count: 9 },
    { color: '#0ea5e9', width: '60%', label: 'Reviewing', count: 18 }
  ];

  return (
    <div 
      className="bg-gray-700 p-6 rounded-lg cursor-pointer hover:bg-gray-600 transition-colors duration-200 group"
      onClick={() => onViewDetails && onViewDetails(data)}
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-white">Simulation Alerts</h3>
        {onViewDetails && (
          <EyeIcon className="w-5 h-5 text-gray-400 group-hover:text-blue-400 transition-colors" />
        )}
      </div>
      <p className="text-gray-300 text-sm mb-6">
        Monitor user interactions with simulations and track failed attempts or suspicious responses.
        {onViewDetails && <span className="text-blue-400 ml-1">Click for details →</span>}
      </p>
      
      {/* Simulation Results Visualization */}
      <div className="relative h-32 bg-gray-600 rounded-lg mb-4 overflow-hidden">
        {/* Grid background */}
        <div className="absolute inset-0 opacity-20">
          <svg width="100%" height="100%">
            <defs>
              <pattern id="grid" width="20" height="20" patternUnits="userSpaceOnUse">
                <path d="M 20 0 L 0 0 0 20" fill="none" stroke="#374151" strokeWidth="1"/>
              </pattern>
            </defs>
            <rect width="100%" height="100%" fill="url(#grid)" />
          </svg>
        </div>
        
        {/* Simulation interaction dots */}
        {dots.map(dot => (
          <div
            key={dot.id}
            className="absolute w-2 h-2 rounded-full transition-all duration-300 hover:scale-150 cursor-pointer"
            style={{
              left: `${dot.x}%`,
              top: `${dot.y}%`,
              backgroundColor: dot.color,
              boxShadow: dot.color !== '#6b7280' ? `0 0 8px ${dot.color}60` : 'none'
            }}
            title={`${dot.type} - Click for details`}
          />
        ))}
      </div>

      {/* Simulation Alert Status Bars */}
      <div className="space-y-2">
        {simulationAlertBars.map((bar, index) => (
          <div key={index} className="flex items-center text-sm">
            <div className="w-20 text-gray-300 text-xs">{bar.label}</div>
            <div className="flex-1 bg-gray-600 rounded-full h-2 mx-3">
              <div
                className="h-2 rounded-full transition-all duration-500"
                style={{ 
                  backgroundColor: bar.color, 
                  width: bar.width 
                }}
              />
            </div>
            <div className="w-8 text-gray-300 text-xs text-right">
              {bar.count}
            </div>
          </div>
        ))}
      </div>

      {/* Status indicators */}
      <div className="flex justify-center space-x-3 mt-4">
        <div className="flex items-center">
          <div className="w-3 h-3 bg-green-500 rounded-full mr-2"></div>
          <span className="text-gray-300 text-xs">Passed</span>
        </div>
        <div className="flex items-center">
          <div className="w-3 h-3 bg-yellow-500 rounded-full mr-2"></div>
          <span className="text-gray-300 text-xs">Flagged</span>
        </div>
        <div className="flex items-center">
          <div className="w-3 h-3 bg-orange-500 rounded-full mr-2"></div>
          <span className="text-gray-300 text-xs">Suspicious</span>
        </div>
        <div className="flex items-center">
          <div className="w-3 h-3 bg-red-500 rounded-full mr-2"></div>
          <span className="text-gray-300 text-xs">Failed</span>
        </div>
      </div>
    </div>
  );
};

export default SystemAlertsWidget;