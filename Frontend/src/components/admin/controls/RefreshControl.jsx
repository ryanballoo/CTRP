import React from 'react';
import { 
  ArrowPathIcon,
  ClockIcon,
  Cog6ToothIcon
} from '@heroicons/react/24/outline';

const RefreshControl = ({ 
  onRefresh, 
  loading, 
  lastUpdated, 
  autoRefresh, 
  onToggleAutoRefresh,
  refreshInterval = 30000,
  onIntervalChange 
}) => {
  
  // Format last updated time
  const formatLastUpdated = (date) => {
    if (!date) return 'Never';
    
    const now = new Date();
    const diff = now - date;
    
    if (diff < 60000) return 'Just now';
    if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
    if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;
    return date.toLocaleDateString();
  };

  const intervalOptions = [
    { value: 10000, label: '10s' },
    { value: 30000, label: '30s' },
    { value: 60000, label: '1m' },
    { value: 300000, label: '5m' },
    { value: 600000, label: '10m' }
  ];

  return (
    <div className="flex items-center space-x-4 bg-slate-800 px-4 py-2 rounded-lg border border-slate-600/20">
      
      {/* Manual Refresh Button */}
      <button
        onClick={onRefresh}
        disabled={loading}
        className={`
          flex items-center space-x-2 px-3 py-1.5 rounded-md text-sm font-medium
          transition-all duration-200
          ${loading 
            ? 'bg-slate-700 text-gray-400 cursor-not-allowed' 
            : 'bg-blue-600 hover:bg-blue-700 text-white hover:scale-105'
          }
        `}
        title="Refresh dashboard data"
      >
        <ArrowPathIcon 
          className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} 
        />
        <span>{loading ? 'Refreshing...' : 'Refresh'}</span>
      </button>

      {/* Last Updated */}
      <div className="flex items-center space-x-1 text-sm text-gray-400">
        <ClockIcon className="w-4 h-4" />
        <span>Updated {formatLastUpdated(lastUpdated)}</span>
      </div>

      {/* Auto-refresh Toggle */}
      <div className="flex items-center space-x-2">
        <span className="text-sm text-gray-400">Auto-refresh</span>
        <button
          onClick={onToggleAutoRefresh}
          className={`
            relative inline-flex h-5 w-9 items-center rounded-full transition-colors
            ${autoRefresh ? 'bg-blue-600' : 'bg-slate-600'}
          `}
          title={`${autoRefresh ? 'Disable' : 'Enable'} auto-refresh`}
        >
          <span
            className={`
              inline-block h-3 w-3 rounded-full bg-white transition-transform
              ${autoRefresh ? 'translate-x-5' : 'translate-x-1'}
            `}
          />
        </button>
      </div>

      {/* Refresh Interval Selector */}
      {autoRefresh && onIntervalChange && (
        <div className="flex items-center space-x-2">
          <Cog6ToothIcon className="w-4 h-4 text-gray-400" />
          <select
            value={refreshInterval}
            onChange={(e) => onIntervalChange(parseInt(e.target.value))}
            className="bg-slate-700 border border-slate-600 rounded px-2 py-1 text-sm text-white focus:outline-none focus:ring-1 focus:ring-blue-500"
            title="Set refresh interval"
          >
            {intervalOptions.map(option => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Status Indicator */}
      <div className="flex items-center space-x-1">
        <div 
          className={`
            w-2 h-2 rounded-full 
            ${loading ? 'bg-yellow-400 animate-pulse' : 'bg-green-400'}
          `}
          title={loading ? 'Loading data...' : 'Data is up to date'}
        />
        <span className="text-xs text-gray-500">
          {loading ? 'Loading' : 'Live'}
        </span>
      </div>

    </div>
  );
};

export default RefreshControl;