// Frontend/src/components/admin/EmployeeManagement.jsx
import React, { useState, useEffect, useCallback } from 'react';
import { 
  MagnifyingGlassIcon, 
  UserIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  XCircleIcon,
  EllipsisVerticalIcon,
  TrashIcon
} from '@heroicons/react/24/outline';
import { getEmployeeList, deleteEmployees } from '../../services/employeeService';
import { riskService } from '../../services/riskService';
import ConfirmDeleteModal from './modals/ConfirmDeleteModal';
import { toast } from 'react-hot-toast';

const EmployeeManagement = () => {
  // State management
  const [employees, setEmployees] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedDepartment, setSelectedDepartment] = useState('all');
  const [selectedStatus, setSelectedStatus] = useState('all');
  const [departments, setDepartments] = useState([]);
  const [totalCount, setTotalCount] = useState(0);

  // Multi-select and deletion state
  const [selectedEmployees, setSelectedEmployees] = useState(new Set());
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  // Individual employee action menu state
  const [openDropdownId, setOpenDropdownId] = useState(null);
  const [employeeToDelete, setEmployeeToDelete] = useState(null);

  // Debounced search to avoid excessive API calls
  const [searchDebounce, setSearchDebounce] = useState('');
  
  useEffect(() => {
    const timer = setTimeout(() => {
      setSearchDebounce(searchTerm);
    }, 300);
    
    return () => clearTimeout(timer);
  }, [searchTerm]);

  // Fetch employees with current filters
  const fetchEmployees = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      const params = {
        search: searchDebounce,
        department: selectedDepartment,
        status: selectedStatus
      };
      
      // Fetch both employee list and risk data
      const [employeeResponse, riskResponse] = await Promise.all([
        getEmployeeList(params),
        riskService.getOrganizationRiskOverview().catch(() => ({ organization_risk_overview: [] }))
      ]);
      
      if (employeeResponse.data.success) {
        let employees = employeeResponse.data.data.employees;
        
        // Merge risk data with employee data
        if (riskResponse.organization_risk_overview) {
          const riskMap = new Map();
          riskResponse.organization_risk_overview.forEach(emp => {
            if (emp.userID) {
              riskMap.set(emp.userID, emp.current_risk_score);
            }
          });
          
          employees = employees.map(emp => ({
            ...emp,
            current_risk_score: riskMap.get(emp.userID) || emp.risk_score || 0
          }));
        }
        
        setEmployees(employees);
        setTotalCount(employeeResponse.data.data.total_count);
        setDepartments(employeeResponse.data.data.filters.departments);
      } else {
        throw new Error('Failed to fetch employee data');
      }
    } catch (err) {
      console.error('Error fetching employees:', err);
      setError(err.response?.data?.message || 'Failed to load employee data');
    } finally {
      setLoading(false);
    }
  }, [searchDebounce, selectedDepartment, selectedStatus]);

  // Load employees on component mount and filter changes
  useEffect(() => {
    fetchEmployees();
  }, [fetchEmployees]);

  // Status display helpers
  const getStatusBadge = (status) => {
    const statusConfig = {
      'ACTIVE': { 
        icon: CheckCircleIcon, 
        className: 'bg-green-100 text-green-800 border-green-200',
        text: 'Active'
      },
      'INACTIVE': { 
        icon: ExclamationTriangleIcon, 
        className: 'bg-yellow-100 text-yellow-800 border-yellow-200',
        text: 'Inactive'
      },
      'DISABLED': { 
        icon: XCircleIcon, 
        className: 'bg-red-100 text-red-800 border-red-200',
        text: 'Disabled'
      }
    };
    
    const config = statusConfig[status] || statusConfig['INACTIVE'];
    const Icon = config.icon;
    
    return (
      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${config.className}`}>
        <Icon className="w-3 h-3 mr-1" />
        {config.text}
      </span>
    );
  };

  // Risk level display
  const getRiskBadge = (employee) => {
    const riskScore = employee.current_risk_score;
    if (riskScore === null || riskScore === undefined || riskScore === 0) {
      return <span className="text-gray-400 text-sm">Not assessed</span>;
    }
    
    const risk = parseFloat(riskScore);
    let config;
    
    // Risk score is 0-100 scale from backend
    if (risk >= 70) {
      config = { className: 'bg-red-100 text-red-800', text: 'High' };
    } else if (risk >= 40) {
      config = { className: 'bg-yellow-100 text-yellow-800', text: 'Medium' };
    } else {
      config = { className: 'bg-green-100 text-green-800', text: 'Low' };
    }
    
    return (
      <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${config.className}`}>
        {config.text} ({risk})
      </span>
    );
  };

  // Format date helper
  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    try {
      const date = new Date(dateString);
      return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      });
    } catch {
      return 'Invalid Date';
    }
  };

  // Filter reset
  const resetFilters = () => {
    setSearchTerm('');
    setSelectedDepartment('all');
    setSelectedStatus('all');
  };

  // Employee selection handlers
  const handleSelectEmployee = (employeeId) => {
    const newSelected = new Set(selectedEmployees);
    if (newSelected.has(employeeId)) {
      newSelected.delete(employeeId);
    } else {
      newSelected.add(employeeId);
    }
    setSelectedEmployees(newSelected);
  };

  const handleSelectAll = () => {
    if (selectedEmployees.size === employees.length) {
      setSelectedEmployees(new Set());
    } else {
      setSelectedEmployees(new Set(employees.map(emp => emp.userID)));
    }
  };

  // Deletion handlers
  const handleDeleteSelected = () => {
    if (selectedEmployees.size === 0) {
      toast.error('Please select employees to delete');
      return;
    }
    setShowDeleteModal(true);
  };

  const handleDeleteAll = () => {
    if (employees.length === 0) {
      toast.error('No employees to delete');
      return;
    }
    setSelectedEmployees(new Set(employees.map(emp => emp.userID)));
    setShowDeleteModal(true);
  };

  const confirmDeletion = async () => {
    if (selectedEmployees.size === 0) return;

    try {
      setIsDeleting(true);
      const employeeIDs = Array.from(selectedEmployees);
      
      const response = await deleteEmployees(employeeIDs);
      
      // Handle detailed backend response
      if (response.data) {
        const { summary, failed_deletions } = response.data;
        
        if (summary) {
          // Success message based on backend summary
          const isIndividualDelete = employeeToDelete !== null;
          const successMessage = isIndividualDelete
            ? `Employee "${employeeToDelete.firstName} ${employeeToDelete.lastName}" deleted successfully`
            : summary.successful_deletions === 1 
              ? 'Employee deleted successfully' 
              : `${summary.successful_deletions} employees deleted successfully`;
          
          toast.success(successMessage);
          
          // Show warnings for failed deletions if any
          if (failed_deletions && failed_deletions.length > 0) {
            failed_deletions.forEach(failed => {
              toast.error(`Failed to delete ${failed.name}: ${failed.error}`);
            });
          }
        } else {
          // Fallback success message
          toast.success('Deletion completed successfully');
        }
      }
      
      // Clear selection and refresh employee list
      setSelectedEmployees(new Set());
      setEmployeeToDelete(null);
      setShowDeleteModal(false);
      await fetchEmployees();
      
    } catch (error) {
      console.error('Delete error:', error);
      
      // Enhanced error handling for backend validation errors
      let errorMessage = 'Failed to delete employees. Please try again.';
      
      if (error.response?.data) {
        const errorData = error.response.data;
        
        if (errorData.validation_errors) {
          // Handle validation errors from backend
          const validationMessages = errorData.validation_errors
            .map(err => `${err.employeeID}: ${err.error}`)
            .join(', ');
          errorMessage = `Validation failed: ${validationMessages}`;
        } else if (errorData.message) {
          errorMessage = errorData.message;
        } else if (errorData.error) {
          errorMessage = errorData.error;
        }
      }
      
      toast.error(errorMessage);
    } finally {
      setIsDeleting(false);
    }
  };

  const cancelDeletion = () => {
    setShowDeleteModal(false);
    setEmployeeToDelete(null);
    // Keep selectedEmployees as is for bulk operations, only reset if individual delete
    if (employeeToDelete) {
      setSelectedEmployees(new Set());
    }
  };

  // Helper functions for delete modal
  const getSelectedEmployeeNames = () => {
    if (employeeToDelete) {
      return [employeeToDelete.fullName];
    }
    return employees
      .filter(emp => selectedEmployees.has(emp.userID))
      .map(emp => emp.fullName);
  };

  // Individual employee action handlers
  const toggleDropdown = (employeeId) => {
    setOpenDropdownId(openDropdownId === employeeId ? null : employeeId);
  };

  const handleDeleteSingleEmployee = (employee) => {
    setEmployeeToDelete(employee);
    setSelectedEmployees(new Set([employee.userID]));
    setOpenDropdownId(null);
    setShowDeleteModal(true);
  };

  const handleEmployeeAction = (employeeId, action) => {
    if (action === 'menu') {
      toggleDropdown(employeeId);
    } else {
      // Future actions can be added here
      alert(`Action "${action}" for employee ${employeeId} - Feature coming soon!`);
    }
  };

  // Close dropdown when clicking outside
  const handleClickOutside = (event) => {
    if (!event.target.closest('.employee-dropdown')) {
      setOpenDropdownId(null);
    }
  };

  React.useEffect(() => {
    document.addEventListener('click', handleClickOutside);
    return () => document.removeEventListener('click', handleClickOutside);
  }, []);

  if (loading && employees.length === 0) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="text-gray-400 mt-4">Loading employees...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-xl font-semibold text-white">Employee Directory</h3>
          <p className="text-gray-400 mt-1">
            Manage and monitor all employees in your organization
          </p>
        </div>
        
        {/* Employee Deletion Actions */}
        <div className="flex items-center space-x-3">
          {selectedEmployees.size > 0 && (
            <button
              onClick={handleDeleteSelected}
              className="inline-flex items-center px-4 py-2 bg-red-600 border border-transparent rounded-md text-sm font-medium text-white hover:bg-red-700 transition-colors"
            >
              <TrashIcon className="w-4 h-4 mr-2" />
              Delete Selected ({selectedEmployees.size})
            </button>
          )}
          
          {employees.length > 0 && (
            <button
              onClick={handleDeleteAll}
              className="inline-flex items-center px-4 py-2 border border-red-600 rounded-md text-sm font-medium text-red-400 bg-transparent hover:bg-red-600 hover:text-white transition-colors"
            >
              <TrashIcon className="w-4 h-4 mr-2" />
              Delete All
            </button>
          )}
        </div>
      </div>

      {/* Filters */}
      <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg p-6 border border-slate-600/20">
        <div className="flex flex-col sm:flex-row gap-4">
          {/* Search */}
          <div className="flex-1">
            <div className="relative">
              <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search by name or email..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 bg-[#1a1a1a] border border-gray-600 rounded-md text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
              />
            </div>
          </div>
          
          {/* Department Filter */}
          <div className="sm:w-48">
            <select
              value={selectedDepartment}
              onChange={(e) => setSelectedDepartment(e.target.value)}
              className="w-full px-3 py-2 bg-[#1a1a1a] border border-gray-600 rounded-md text-white focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
            >
              <option value="all">All Departments</option>
              {departments.map(dept => (
                <option key={dept} value={dept}>{dept}</option>
              ))}
            </select>
          </div>
          
          {/* Status Filter */}
          <div className="sm:w-32">
            <select
              value={selectedStatus}
              onChange={(e) => setSelectedStatus(e.target.value)}
              className="w-full px-3 py-2 bg-[#1a1a1a] border border-gray-600 rounded-md text-white focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
            >
              <option value="all">All Status</option>
              <option value="ACTIVE">Active</option>
              <option value="INACTIVE">Inactive</option>
              <option value="DISABLED">Disabled</option>
            </select>
          </div>
          
          {/* Clear Filters */}
          {(searchTerm || selectedDepartment !== 'all' || selectedStatus !== 'all') && (
            <button
              onClick={resetFilters}
              className="px-4 py-2 text-sm text-gray-400 hover:text-white border border-gray-600 rounded-md hover:border-gray-500 transition-colors"
            >
              Clear
            </button>
          )}
        </div>
        
        {/* Results Count */}
        <div className="mt-4 flex items-center justify-between">
          <p className="text-sm text-gray-400">
            Showing {employees.length} of {totalCount} employees
          </p>
          {loading && (
            <div className="flex items-center">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-500 mr-2"></div>
              <span className="text-sm text-gray-400">Updating...</span>
            </div>
          )}
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-900/20 border border-red-500 rounded-lg p-4">
          <div className="flex items-center">
            <ExclamationTriangleIcon className="w-5 h-5 text-red-400 mr-2" />
            <span className="text-red-400">{error}</span>
            <button
              onClick={fetchEmployees}
              className="ml-auto text-sm text-red-400 hover:text-red-300 underline"
            >
              Retry
            </button>
          </div>
        </div>
      )}

      {/* Employee Table */}
      <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg overflow-hidden border border-slate-600/20">
        {employees.length === 0 ? (
          <div className="text-center py-12">
            <UserIcon className="w-12 h-12 text-gray-600 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-400 mb-2">No employees found</h3>
            <p className="text-gray-500">
              {searchTerm || selectedDepartment !== 'all' || selectedStatus !== 'all' 
                ? 'Try adjusting your filters or search criteria'
                : 'No employees have been added to your organization yet'
              }
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-700">
              <thead className="bg-gradient-to-r from-slate-900 to-slate-950">
                <tr>
                  <th className="px-6 py-3 text-left">
                    <input
                      type="checkbox"
                      checked={employees.length > 0 && selectedEmployees.size === employees.length}
                      onChange={handleSelectAll}
                      className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-600 bg-gray-700 rounded"
                    />
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Employee
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Department
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Risk Level
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Date Added
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                    Last Login
                  </th>
                  <th className="relative px-6 py-3">
                    <span className="sr-only">Actions</span>
                  </th>
                </tr>
              </thead>
              <tbody className="bg-gradient-to-r from-slate-800 to-slate-900 divide-y divide-slate-600/30">
                {employees.map((employee) => (
                  <tr key={employee.userID} className="hover:bg-slate-700/50 transition-colors">
                    {/* Checkbox */}
                    <td className="px-6 py-4 whitespace-nowrap">
                      <input
                        type="checkbox"
                        checked={selectedEmployees.has(employee.userID)}
                        onChange={() => handleSelectEmployee(employee.userID)}
                        className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-600 bg-gray-700 rounded"
                      />
                    </td>
                    {/* Employee Info */}
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        <div className="flex-shrink-0 h-10 w-10">
                          <div className="h-10 w-10 rounded-full bg-gray-600 flex items-center justify-center">
                            <UserIcon className="w-5 h-5 text-gray-400" />
                          </div>
                        </div>
                        <div className="ml-4">
                          <div className="text-sm font-medium text-white">
                            {employee.fullName}
                          </div>
                          <div className="text-sm text-gray-400">
                            {employee.email}
                          </div>
                        </div>
                      </div>
                    </td>
                    
                    {/* Department */}
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm text-gray-300">
                        {employee.department || 'Not specified'}
                      </span>
                    </td>
                    
                    {/* Status */}
                    <td className="px-6 py-4 whitespace-nowrap">
                      {getStatusBadge(employee.status)}
                    </td>
                    
                    {/* Risk Level */}
                    <td className="px-6 py-4 whitespace-nowrap">
                      {getRiskBadge(employee)}
                    </td>
                    
                    {/* Date Added */}
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                      {formatDate(employee.dateCreated)}
                    </td>
                    
                    {/* Last Login */}
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                      {formatDate(employee.lastLogin)}
                    </td>
                    
                    {/* Actions */}
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <div className="relative employee-dropdown">
                        <button
                          onClick={() => handleEmployeeAction(employee.userID, 'menu')}
                          className="text-gray-400 hover:text-white p-1 rounded-full hover:bg-gray-600 transition-colors"
                          title="Employee actions"
                        >
                          <EllipsisVerticalIcon className="w-5 h-5" />
                        </button>

                        {/* Dropdown Menu */}
                        {openDropdownId === employee.userID && (
                          <div className="absolute right-0 mt-2 w-48 bg-gradient-to-r from-slate-900 to-slate-950 rounded-md shadow-lg border border-slate-600/20 z-10">
                            <div className="py-1">
                              <button
                                onClick={() => handleDeleteSingleEmployee(employee)}
                                className="flex items-center w-full px-4 py-2 text-sm text-red-400 hover:bg-red-600/20 hover:text-red-300 transition-colors"
                              >
                                <TrashIcon className="w-4 h-4 mr-3" />
                                Delete Employee
                              </button>
                              
                              {/* Future actions can be added here */}
                              <div className="border-t border-gray-600 my-1"></div>
                              <button
                                onClick={() => {
                                  setOpenDropdownId(null);
                                  alert(`View ${employee.fullName} details - Feature coming soon!`);
                                }}
                                className="flex items-center w-full px-4 py-2 text-sm text-gray-400 hover:bg-gray-700 hover:text-gray-300 transition-colors"
                              >
                                <UserIcon className="w-4 h-4 mr-3" />
                                View Details
                              </button>
                            </div>
                          </div>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Delete Confirmation Modal */}
      <ConfirmDeleteModal
        isOpen={showDeleteModal}
        onClose={cancelDeletion}
        onConfirm={confirmDeletion}
        employeeCount={selectedEmployees.size}
        employeeNames={getSelectedEmployeeNames()}
        isDeleting={isDeleting}
      />
    </div>
  );
};

export default EmployeeManagement;