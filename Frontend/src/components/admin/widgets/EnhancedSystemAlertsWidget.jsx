import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import employeeAnalyticsService from '../../../services/employeeAnalyticsService';
// Recharts imports removed - using grid format instead of radar chart

const EnhancedSystemAlertsWidget = ({ data, loading, onViewDetails, onEmployeeAnalytics }) => {
  const navigate = useNavigate();
  const [analyticsData, setAnalyticsData] = useState(null);
  const [isLoadingAnalytics, setIsLoadingAnalytics] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchEmployeeAnalytics();
  }, []);

  const fetchEmployeeAnalytics = async () => {
    try {
      setIsLoadingAnalytics(true);
      setError(null);

      // Fetch real employee analytics data
      const response = await employeeAnalyticsService.getOrganizationAnalytics();
      
      if (response && response.department_analytics) {
        setAnalyticsData(response);
        
        // Generate simulation dots based on real data
        // Simulation dots no longer needed with page navigation
      } else {
        // No data available - show empty state
        // Error handled by setError above
      }
    } catch (err) {
      console.error('Error fetching employee analytics:', err);
      setError(err.message);
      
      // Show empty state on error
    } finally {
      setIsLoadingAnalytics(false);
    }
  };

  const handleViewDetails = () => {
    navigate('/admin/simulation-analytics');
  };

  return (
    <div 
      className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg cursor-pointer hover:from-slate-800 hover:to-slate-900 transition-all duration-200 group border border-slate-600/20"
      onClick={handleViewDetails}
    >
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-lg font-semibold text-white">Simulation Analytics</h3>
          <p className="text-xs text-gray-400">Department security performance overview</p>
        </div>
        <div className="flex items-center space-x-2">
          {isLoadingAnalytics && (
            <div className="animate-pulse">
              <div className="w-4 h-4 bg-blue-500 rounded-full"></div>
            </div>
          )}
          {error && (
            <div className="w-2 h-2 bg-red-500 rounded-full" title={`Error: ${error}`}></div>
          )}
          <svg 
            className="w-5 h-5 text-gray-400 group-hover:text-blue-400 transition-colors" 
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
          </svg>
        </div>
      </div>
      
      {/* Department Risk Cards - Compact Overview */}
      <div className="space-y-3">
        {isLoadingAnalytics ? (
          <div className="flex items-center justify-center py-8">
            <div className="text-white text-sm">Loading department data...</div>
          </div>
        ) : analyticsData?.department_analytics && analyticsData.department_analytics.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {analyticsData.department_analytics.slice(0, 4).map((dept, index) => {
              const clickRate = dept.click_rate || 0;
              const openRate = dept.open_rate || 0;
              const riskScore = (clickRate + openRate) / 2;
              
              let riskLevel = 'Low';
              let riskColor = 'bg-green-500';
              let borderColor = 'border-green-400';
              
              if (riskScore > 0.5) {
                riskLevel = 'High';
                riskColor = 'bg-red-500';
                borderColor = 'border-red-400';
              } else if (riskScore > 0.3) {
                riskLevel = 'Medium';
                riskColor = 'bg-yellow-500';
                borderColor = 'border-yellow-400';
              }
              
              return (
                <div
                  key={dept.department}
                  className={`bg-gray-800 rounded-lg p-3 border ${borderColor} transition-all duration-200 hover:scale-105`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <h6 className="text-white font-medium text-sm">{dept.department}</h6>
                    <span className={`px-2 py-1 rounded text-xs font-medium ${riskColor} text-white`}>
                      {riskLevel}
                    </span>
                  </div>
                  
                  <div className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-300">Employees:</span>
                      <span className="text-white">{dept.employee_count}</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-300">Open Rate:</span>
                      <span className="text-white">{(openRate * 100).toFixed(1)}%</span>
                    </div>
                    <div className="flex justify-between text-xs">
                      <span className="text-gray-300">Click Rate:</span>
                      <span className="text-white">{(clickRate * 100).toFixed(1)}%</span>
                    </div>
                  </div>
                  
                  {/* Risk indicator bar */}
                  <div className="mt-2 bg-gray-600 rounded-full h-1.5 overflow-hidden">
                    <div
                      className={`h-full ${riskColor} transition-all duration-300`}
                      style={{ width: `${Math.min(riskScore * 100, 100)}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="flex items-center justify-center py-8 text-gray-400">
            <p className="text-sm">No department data available</p>
          </div>
        )}
        
        {/* View More Indicator */}
        {analyticsData?.department_analytics && analyticsData.department_analytics.length > 4 && (
          <div className="text-center pt-2">
            <span className="text-gray-400 text-xs">
              +{analyticsData.department_analytics.length - 4} more departments
            </span>
          </div>
        )}
      </div>

    </div>
  );
};

export default EnhancedSystemAlertsWidget;