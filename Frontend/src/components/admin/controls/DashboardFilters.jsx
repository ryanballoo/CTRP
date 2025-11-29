import React, { useState } from 'react';
import { 
  FunnelIcon,
  ChevronDownIcon,
  CalendarIcon,
  BuildingOfficeIcon,
  UserGroupIcon,
  XMarkIcon
} from '@heroicons/react/24/outline';

const DashboardFilters = ({ 
  onFiltersChange, 
  initialFilters = {},
  className = "" 
}) => {
  const [filters, setFilters] = useState({
    dateRange: initialFilters.dateRange || 'last30days',
    department: initialFilters.department || 'all',
    userRole: initialFilters.userRole || 'all',
    riskLevel: initialFilters.riskLevel || 'all',
    ...initialFilters
  });

  const [showFilters, setShowFilters] = useState(false);

  // Filter options
  const dateRangeOptions = [
    { value: 'last7days', label: 'Last 7 Days' },
    { value: 'last30days', label: 'Last 30 Days' },
    { value: 'last90days', label: 'Last 90 Days' },
    { value: 'last6months', label: 'Last 6 Months' },
    { value: 'last1year', label: 'Last Year' },
    { value: 'custom', label: 'Custom Range' }
  ];

  const departmentOptions = [
    { value: 'all', label: 'All Departments' },
    { value: 'it', label: 'Information Technology' },
    { value: 'hr', label: 'Human Resources' },
    { value: 'finance', label: 'Finance' },
    { value: 'operations', label: 'Operations' },
    { value: 'marketing', label: 'Marketing' },
    { value: 'sales', label: 'Sales' },
    { value: 'legal', label: 'Legal' },
    { value: 'executive', label: 'Executive' }
  ];

  const userRoleOptions = [
    { value: 'all', label: 'All Roles' },
    { value: 'admin', label: 'Administrators' },
    { value: 'manager', label: 'Managers' },
    { value: 'employee', label: 'Employees' },
    { value: 'contractor', label: 'Contractors' },
    { value: 'intern', label: 'Interns' }
  ];

  const riskLevelOptions = [
    { value: 'all', label: 'All Risk Levels' },
    { value: 'critical', label: 'Critical (8-10)' },
    { value: 'high', label: 'High (6-7)' },
    { value: 'medium', label: 'Medium (4-5)' },
    { value: 'low', label: 'Low (1-3)' }
  ];

  const handleFilterChange = (filterType, value) => {
    const newFilters = { ...filters, [filterType]: value };
    setFilters(newFilters);
    
    if (onFiltersChange) {
      onFiltersChange(newFilters);
    }
  };

  const clearAllFilters = () => {
    const defaultFilters = {
      dateRange: 'last30days',
      department: 'all',
      userRole: 'all',
      riskLevel: 'all'
    };
    setFilters(defaultFilters);
    
    if (onFiltersChange) {
      onFiltersChange(defaultFilters);
    }
  };

  const getActiveFilterCount = () => {
    return Object.values(filters).filter(value => value !== 'all' && value !== 'last30days').length;
  };

  const renderSelectField = (label, value, options, onChange, IconComponent) => (
    <div className="space-y-1">
      <label className="block text-sm font-medium text-gray-300">
        <IconComponent className="inline w-4 h-4 mr-1" />
        {label}
      </label>
      <div className="relative">
        <select
          value={value}
          onChange={(e) => onChange(e.target.value)}
          className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm
                   focus:ring-2 focus:ring-blue-500 focus:border-transparent
                   appearance-none cursor-pointer hover:border-slate-500 transition-colors"
        >
          {options.map(option => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        <ChevronDownIcon className="absolute right-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none" />
      </div>
    </div>
  );

  return (
    <div className={`bg-gradient-to-r from-slate-800 to-slate-900 border border-slate-600/20 rounded-lg ${className}`}>
      {/* Filter Header */}
      <div className="flex items-center justify-between p-4 border-b border-slate-600/30">
        <div className="flex items-center space-x-2">
          <FunnelIcon className="w-5 h-5 text-blue-400" />
          <h3 className="text-lg font-semibold text-white">Dashboard Filters</h3>
          {getActiveFilterCount() > 0 && (
            <span className="bg-blue-600 text-white text-xs px-2 py-1 rounded-full">
              {getActiveFilterCount()} active
            </span>
          )}
        </div>
        
        <div className="flex items-center space-x-2">
          {getActiveFilterCount() > 0 && (
            <button
              onClick={clearAllFilters}
              className="text-gray-400 hover:text-white text-sm flex items-center space-x-1 transition-colors"
            >
              <XMarkIcon className="w-4 h-4" />
              <span>Clear All</span>
            </button>
          )}
          
          <button
            onClick={() => setShowFilters(!showFilters)}
            className="text-blue-400 hover:text-blue-300 text-sm font-medium transition-colors"
          >
            {showFilters ? 'Hide Filters' : 'Show Filters'}
          </button>
        </div>
      </div>

      {/* Filter Controls */}
      {showFilters && (
        <div className="p-4">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            
            {/* Date Range Filter */}
            {renderSelectField(
              'Date Range',
              filters.dateRange,
              dateRangeOptions,
              (value) => handleFilterChange('dateRange', value),
              CalendarIcon
            )}

            {/* Department Filter */}
            {renderSelectField(
              'Department',
              filters.department,
              departmentOptions,
              (value) => handleFilterChange('department', value),
              BuildingOfficeIcon
            )}

            {/* User Role Filter */}
            {renderSelectField(
              'User Role',
              filters.userRole,
              userRoleOptions,
              (value) => handleFilterChange('userRole', value),
              UserGroupIcon
            )}

            {/* Risk Level Filter */}
            {renderSelectField(
              'Risk Level',
              filters.riskLevel,
              riskLevelOptions,
              (value) => handleFilterChange('riskLevel', value),
              FunnelIcon
            )}

          </div>

          {/* Custom Date Range (shown when custom is selected) */}
          {filters.dateRange === 'custom' && (
            <div className="mt-4 p-4 bg-slate-800 rounded-lg border border-slate-600">
              <h4 className="text-sm font-medium text-white mb-3">Custom Date Range</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm text-gray-300 mb-1">Start Date</label>
                  <input
                    type="date"
                    className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm
                             focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
                <div>
                  <label className="block text-sm text-gray-300 mb-1">End Date</label>
                  <input
                    type="date"
                    className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm
                             focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
              </div>
            </div>
          )}

          {/* Filter Summary */}
          <div className="mt-4 p-3 bg-slate-800 rounded-lg">
            <h4 className="text-sm font-medium text-white mb-2">Active Filters Summary</h4>
            <div className="flex flex-wrap gap-2">
              {Object.entries(filters).map(([key, value]) => {
                if (value === 'all' || (key === 'dateRange' && value === 'last30days')) return null;
                
                const getLabel = () => {
                  switch (key) {
                    case 'dateRange':
                      return dateRangeOptions.find(opt => opt.value === value)?.label || value;
                    case 'department':
                      return departmentOptions.find(opt => opt.value === value)?.label || value;
                    case 'userRole':
                      return userRoleOptions.find(opt => opt.value === value)?.label || value;
                    case 'riskLevel':
                      return riskLevelOptions.find(opt => opt.value === value)?.label || value;
                    default:
                      return value;
                  }
                };

                return (
                  <span
                    key={key}
                    className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-blue-600 text-white"
                  >
                    {getLabel()}
                    <button
                      onClick={() => handleFilterChange(key, key === 'dateRange' ? 'last30days' : 'all')}
                      className="ml-1 text-blue-200 hover:text-white"
                    >
                      <XMarkIcon className="w-3 h-3" />
                    </button>
                  </span>
                );
              })}
              
              {getActiveFilterCount() === 0 && (
                <span className="text-sm text-gray-400">No active filters</span>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DashboardFilters;