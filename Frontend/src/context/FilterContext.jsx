import React, { createContext, useContext, useState, useCallback } from 'react';

// Create the Filter Context
const FilterContext = createContext();

// Custom hook to use filter context
export const useFilters = () => {
  const context = useContext(FilterContext);
  if (!context) {
    throw new Error('useFilters must be used within a FilterProvider');
  }
  return context;
};

// Filter Provider Component
export const FilterProvider = ({ children }) => {
  const [filters, setFilters] = useState({
    dateRange: 'last30days',
    department: 'all',
    userRole: 'all',
    riskLevel: 'all'
  });

  const [isFiltersPanelOpen, setIsFiltersPanelOpen] = useState(false);

  // Update filters with callback
  const updateFilters = useCallback((newFilters) => {
    setFilters(prevFilters => ({
      ...prevFilters,
      ...newFilters
    }));
  }, []);

  // Reset all filters to default
  const resetFilters = useCallback(() => {
    setFilters({
      dateRange: 'last30days',
      department: 'all',
      userRole: 'all',
      riskLevel: 'all'
    });
  }, []);

  // Update a single filter
  const updateFilter = useCallback((filterKey, value) => {
    setFilters(prevFilters => ({
      ...prevFilters,
      [filterKey]: value
    }));
  }, []);

  // Get active filter count (excluding defaults)
  const getActiveFilterCount = useCallback(() => {
    return Object.entries(filters).filter(([key, value]) => {
      if (key === 'dateRange') return value !== 'last30days';
      return value !== 'all';
    }).length;
  }, [filters]);

  // Check if filters are active
  const hasActiveFilters = useCallback(() => {
    return getActiveFilterCount() > 0;
  }, [getActiveFilterCount]);

  // Toggle filters panel
  const toggleFiltersPanel = useCallback(() => {
    setIsFiltersPanelOpen(prev => !prev);
  }, []);

  // Get human-readable filter labels
  const getFilterLabels = useCallback(() => {
    // Date range labels
    const dateRangeLabels = {
      'last7days': 'Last 7 Days',
      'last30days': 'Last 30 Days',
      'last90days': 'Last 90 Days',
      'last6months': 'Last 6 Months',
      'last1year': 'Last Year',
      'custom': 'Custom Range'
    };

    // Department labels
    const departmentLabels = {
      'all': 'All Departments',
      'it': 'Information Technology',
      'hr': 'Human Resources',
      'finance': 'Finance',
      'operations': 'Operations',
      'marketing': 'Marketing',
      'sales': 'Sales',
      'legal': 'Legal',
      'executive': 'Executive'
    };

    // User role labels
    const userRoleLabels = {
      'all': 'All Roles',
      'admin': 'Administrators',
      'manager': 'Managers',
      'employee': 'Employees',
      'contractor': 'Contractors',
      'intern': 'Interns'
    };

    // Risk level labels
    const riskLevelLabels = {
      'all': 'All Risk Levels',
      'critical': 'Critical (8-10)',
      'high': 'High (6-7)',
      'medium': 'Medium (4-5)',
      'low': 'Low (1-3)'
    };

    return {
      dateRange: dateRangeLabels[filters.dateRange] || filters.dateRange,
      department: departmentLabels[filters.department] || filters.department,
      userRole: userRoleLabels[filters.userRole] || filters.userRole,
      riskLevel: riskLevelLabels[filters.riskLevel] || filters.riskLevel
    };
  }, [filters]);

  // Apply filters to data (utility function)
  const applyFiltersToData = useCallback((data) => {
    if (!data || !Array.isArray(data)) return data;

    return data.filter(item => {
      // Date range filtering
      if (filters.dateRange !== 'last30days' && item.date) {
        const itemDate = new Date(item.date);
        const now = new Date();
        let cutoffDate = new Date();

        switch (filters.dateRange) {
          case 'last7days':
            cutoffDate.setDate(now.getDate() - 7);
            break;
          case 'last90days':
            cutoffDate.setDate(now.getDate() - 90);
            break;
          case 'last6months':
            cutoffDate.setMonth(now.getMonth() - 6);
            break;
          case 'last1year':
            cutoffDate.setFullYear(now.getFullYear() - 1);
            break;
          default:
            cutoffDate.setDate(now.getDate() - 30);
        }

        if (itemDate < cutoffDate) return false;
      }

      // Department filtering
      if (filters.department !== 'all' && item.department) {
        if (item.department.toLowerCase() !== filters.department.toLowerCase()) {
          return false;
        }
      }

      // User role filtering
      if (filters.userRole !== 'all' && item.role) {
        if (item.role.toLowerCase() !== filters.userRole.toLowerCase()) {
          return false;
        }
      }

      // Risk level filtering
      if (filters.riskLevel !== 'all' && item.riskScore !== undefined) {
        const riskScore = parseFloat(item.riskScore);
        switch (filters.riskLevel) {
          case 'critical':
            if (riskScore < 8) return false;
            break;
          case 'high':
            if (riskScore < 6 || riskScore >= 8) return false;
            break;
          case 'medium':
            if (riskScore < 4 || riskScore >= 6) return false;
            break;
          case 'low':
            if (riskScore >= 4) return false;
            break;
          default:
            // 'all' or unknown risk level - no filtering
            break;
        }
      }

      return true;
    });
  }, [filters]);

  const contextValue = {
    // State
    filters,
    isFiltersPanelOpen,
    
    // Actions
    updateFilters,
    updateFilter,
    resetFilters,
    toggleFiltersPanel,
    setIsFiltersPanelOpen,
    
    // Computed values
    getActiveFilterCount,
    hasActiveFilters,
    getFilterLabels,
    
    // Utilities
    applyFiltersToData
  };

  return (
    <FilterContext.Provider value={contextValue}>
      {children}
    </FilterContext.Provider>
  );
};

export default FilterContext;