import React from 'react';

const SystemAlertsWidget = () => {
  // Mock data for dot matrix visualization
  const generateDots = () => {
    const dots = [];
    for (let i = 0; i < 40; i++) {
      dots.push({
        id: i,
        x: Math.random() * 90 + 5, // 5-95% to stay within bounds
        y: Math.random() * 70 + 15, // 15-85% to stay within bounds
        color: Math.random() > 0.7 ? '#0ea5e9' : '#6b7280' // 30% blue, 70% gray
      });
    }
    return dots;
  };

  const dots = generateDots();

  // Mock alert status bars
  const alertBars = [
    { color: '#0ea5e9', width: '70%', label: 'Active' },
    { color: '#10b981', width: '45%', label: 'Resolved' },
    { color: '#f97316', width: '25%', label: 'Critical' }
  ];

  return (
    <div className="bg-gray-700 p-6 rounded-lg">
      <h3 className="text-lg font-semibold text-white mb-4">System Alerts</h3>
      <p className="text-gray-300 text-sm mb-6">
        Monitor and respond to alerts related to simulation and user activities.
      </p>
      
      {/* Dot Matrix Visualization */}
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
        
        {/* Scatter dots */}
        {dots.map(dot => (
          <div
            key={dot.id}
            className="absolute w-2 h-2 rounded-full transition-all duration-300 hover:scale-150"
            style={{
              left: `${dot.x}%`,
              top: `${dot.y}%`,
              backgroundColor: dot.color,
              boxShadow: dot.color === '#0ea5e9' ? '0 0 8px rgba(14, 165, 233, 0.6)' : 'none'
            }}
          />
        ))}
      </div>

      {/* Alert Status Bars */}
      <div className="space-y-2">
        {alertBars.map((bar, index) => (
          <div key={index} className="flex items-center text-sm">
            <div className="w-16 text-gray-300 text-xs">{bar.label}</div>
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
              {parseInt(bar.width)}
            </div>
          </div>
        ))}
      </div>

      {/* Status indicators */}
      <div className="flex justify-center space-x-4 mt-4">
        <div className="flex items-center">
          <div className="w-3 h-3 bg-green-500 rounded-full mr-2"></div>
          <span className="text-gray-300 text-xs">Normal</span>
        </div>
        <div className="flex items-center">
          <div className="w-3 h-3 bg-yellow-500 rounded-full mr-2"></div>
          <span className="text-gray-300 text-xs">Warning</span>
        </div>
        <div className="flex items-center">
          <div className="w-3 h-3 bg-red-500 rounded-full mr-2"></div>
          <span className="text-gray-300 text-xs">Critical</span>
        </div>
      </div>
    </div>
  );
};

export default SystemAlertsWidget;