import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

// =================================================================
// MOCK EMPLOYEE MANAGEMENT COMPONENT FOR TESTING
// This is a simplified version of the EmployeeManagement component
// Purpose: Test employee listing, filtering, and management features
// =================================================================

// Mock Employee Management Component
const MockEmployeeManagement = () => {
  const [employees, setEmployees] = React.useState([]);
  const [loading, setLoading] = React.useState(true);
  const [searchTerm, setSearchTerm] = React.useState('');
  const [selectedDepartment, setSelectedDepartment] = React.useState('all');
  const [selectedStatus, setSelectedStatus] = React.useState('all');

  // Mock data
  const mockEmployees = [
    {
      userID: '1',
      fullName: 'John Doe',
      email: 'john@company.com',
      department: 'Engineering',
      status: 'ACTIVE',
      individualRisk: 0.3,
      dateCreated: '2024-01-15',
      lastLogin: '2024-12-01'
    },
    {
      userID: '2',
      fullName: 'Jane Smith',
      email: 'jane@company.com',
      department: 'Marketing',
      status: 'INACTIVE',
      individualRisk: 0.7,
      dateCreated: '2024-02-20',
      lastLogin: '2024-11-15'
    }
  ];

  const mockDepartments = ['Engineering', 'Marketing', 'HR'];

  React.useEffect(() => {
    // Simulate API call
    const timer = setTimeout(() => {
      setEmployees(mockEmployees);
      setLoading(false);
    }, 100);
    return () => clearTimeout(timer);
  }, []);

  // Filter employees based on search and filters
  const filteredEmployees = employees.filter(employee => {
    const matchesSearch = searchTerm === '' || 
      employee.fullName.toLowerCase().includes(searchTerm.toLowerCase()) ||
      employee.email.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesDepartment = selectedDepartment === 'all' || 
      employee.department === selectedDepartment;
    
    const matchesStatus = selectedStatus === 'all' || 
      employee.status === selectedStatus;
    
    return matchesSearch && matchesDepartment && matchesStatus;
  });

  const handleSearchChange = (e) => {
    setSearchTerm(e.target.value);
  };

  const handleDepartmentChange = (e) => {
    setSelectedDepartment(e.target.value);
  };

  const handleStatusChange = (e) => {
    setSelectedStatus(e.target.value);
  };

  const resetFilters = () => {
    setSearchTerm('');
    setSelectedDepartment('all');
    setSelectedStatus('all');
  };

  const handleExport = () => {
    console.log('Export functionality clicked');
  };

  const handleAddEmployee = () => {
    console.log('Add employee functionality clicked');
  };

  const handleEmployeeAction = (employeeId, action) => {
    console.log(`Action "${action}" for employee ${employeeId}`);
  };

  if (loading) {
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
        
        <div className="flex items-center space-x-3">
          <button
            onClick={handleExport}
            className="inline-flex items-center px-4 py-2 border border-gray-600 rounded-md text-sm font-medium text-gray-300 bg-transparent hover:bg-gray-700 transition-colors"
          >
            Export
          </button>
          
          <button
            onClick={handleAddEmployee}
            className="inline-flex items-center px-4 py-2 bg-blue-600 border border-transparent rounded-md text-sm font-medium text-white hover:bg-blue-700 transition-colors"
          >
            Add Employee
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-[#2a2a2a] rounded-lg p-6">
        <div className="flex flex-col sm:flex-row gap-4">
          {/* Search */}
          <div className="flex-1">
            <div className="relative">
              <input
                type="text"
                placeholder="Search by name or email..."
                value={searchTerm}
                onChange={handleSearchChange}
                className="w-full pl-4 pr-4 py-2 bg-[#1a1a1a] border border-gray-600 rounded-md text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
              />
            </div>
          </div>
          
          {/* Department Filter */}
          <div className="sm:w-48">
            <select
              value={selectedDepartment}
              onChange={handleDepartmentChange}
              className="w-full px-3 py-2 bg-[#1a1a1a] border border-gray-600 rounded-md text-white focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
            >
              <option value="all">All Departments</option>
              {mockDepartments.map(dept => (
                <option key={dept} value={dept}>{dept}</option>
              ))}
            </select>
          </div>
          
          {/* Status Filter */}
          <div className="sm:w-32">
            <select
              value={selectedStatus}
              onChange={handleStatusChange}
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
      </div>

      {/* Employee Table */}
      <div className="bg-[#2a2a2a] rounded-lg overflow-hidden">
        {filteredEmployees.length === 0 ? (
          <div className="text-center py-12">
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
              <thead className="bg-[#1a1a1a]">
                <tr>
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
                </tr>
              </thead>
              <tbody className="bg-[#2a2a2a] divide-y divide-gray-700">
                {filteredEmployees.map((employee) => (
                  <tr key={employee.userID} className="hover:bg-[#3a3a3a] transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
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
                    
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="text-sm text-gray-300">
                        {employee.department || 'Not specified'}
                      </span>
                    </td>
                    
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${
                        employee.status === 'ACTIVE' 
                          ? 'bg-green-100 text-green-800 border-green-200'
                          : employee.status === 'INACTIVE'
                          ? 'bg-yellow-100 text-yellow-800 border-yellow-200'
                          : 'bg-red-100 text-red-800 border-red-200'
                      }`}>
                        {employee.status === 'ACTIVE' ? 'Active' : 
                         employee.status === 'INACTIVE' ? 'Inactive' : 'Disabled'}
                      </span>
                    </td>
                    
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                        employee.individualRisk >= 0.7
                          ? 'bg-red-100 text-red-800'
                          : employee.individualRisk >= 0.4
                          ? 'bg-yellow-100 text-yellow-800'
                          : 'bg-green-100 text-green-800'
                      }`}>
                        {employee.individualRisk >= 0.7 ? 'High' :
                         employee.individualRisk >= 0.4 ? 'Medium' : 'Low'} 
                        ({(employee.individualRisk * 100).toFixed(1)}%)
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};

// =================================================================
// EMPLOYEE MANAGEMENT COMPONENT TESTING SUITE
// =================================================================

describe('EmployeeManagement Component', () => {
  // =================================================================
  // GROUP 1: RENDERING & DATA DISPLAY TESTS
  // =================================================================
  describe('Rendering & Data Display Tests', () => {
    // TEST 1: Initial Page Load
    test('renders employee management with header and controls', async () => {
      render(<MockEmployeeManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('Employee Directory')).toBeInTheDocument();
        expect(screen.getByText('Manage and monitor all employees in your organization')).toBeInTheDocument();
        expect(screen.getByRole('button', { name: /export/i })).toBeInTheDocument();
        expect(screen.getByRole('button', { name: /add employee/i })).toBeInTheDocument();
      });
    });

    // TEST 2: Employee Data Display - FIXED: Use specific text content checks
    test('displays employee data in table after loading', async () => {
      render(<MockEmployeeManagement />);

      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
        expect(screen.getByText('john@company.com')).toBeInTheDocument();
        expect(screen.getByText('Jane Smith')).toBeInTheDocument();
        expect(screen.getByText('jane@company.com')).toBeInTheDocument();
        
        // Check for department in table context
        const tableCells = screen.getAllByText('Engineering');
        expect(tableCells.length).toBeGreaterThan(0);
      });
    });

    // TEST 3: Status Badge Display - FIXED: Use getAllByText for duplicate content
    test('displays correct status badges for employees', async () => {
      render(<MockEmployeeManagement />);

      await waitFor(() => {
        // Use getAllByText since "Active" appears in multiple places
        const activeElements = screen.getAllByText('Active');
        const inactiveElements = screen.getAllByText('Inactive');
        
        // Should find at least one of each in the table
        expect(activeElements.length).toBeGreaterThan(0);
        expect(inactiveElements.length).toBeGreaterThan(0);
        
        // Verify they appear as badges (not just dropdown options)
        const activeBadges = activeElements.filter(element => 
          element.className.includes('bg-green-100')
        );
        const inactiveBadges = inactiveElements.filter(element => 
          element.className.includes('bg-yellow-100')
        );
        
        expect(activeBadges.length).toBeGreaterThan(0);
        expect(inactiveBadges.length).toBeGreaterThan(0);
      });
    });
  });

  // =================================================================
  // GROUP 2: FILTERING & SEARCH FUNCTIONALITY TESTS
  // =================================================================
  describe('Filtering & Search Functionality Tests', () => {
    // TEST 4: Search Input Functionality
    test('allows typing in search field and filters results', async () => {
      render(<MockEmployeeManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
      });

      const searchInput = screen.getByPlaceholderText('Search by name or email...');
      await userEvent.type(searchInput, 'john');

      expect(searchInput).toHaveValue('john');
      expect(screen.getByText('John Doe')).toBeInTheDocument();
      expect(screen.queryByText('Jane Smith')).not.toBeInTheDocument();
    });

    // TEST 5: Department Filter Selection
    test('filters employees by department', async () => {
      render(<MockEmployeeManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
      });

      const departmentFilter = screen.getByDisplayValue('All Departments');
      await userEvent.selectOptions(departmentFilter, 'Engineering');

      expect(departmentFilter).toHaveValue('Engineering');
      expect(screen.getByText('John Doe')).toBeInTheDocument();
      expect(screen.queryByText('Jane Smith')).not.toBeInTheDocument();
    });

    // TEST 6: Status Filter Selection
    test('filters employees by status', async () => {
      render(<MockEmployeeManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
      });

      const statusFilter = screen.getByDisplayValue('All Status');
      await userEvent.selectOptions(statusFilter, 'ACTIVE');

      expect(statusFilter).toHaveValue('ACTIVE');
      expect(screen.getByText('John Doe')).toBeInTheDocument();
      expect(screen.queryByText('Jane Smith')).not.toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 3: ACTION HANDLERS & INTERACTIVITY TESTS
  // =================================================================
  describe('Action Handlers & Interactivity Tests', () => {
    // TEST 7: Export Button Functionality
    test('handles export button click', async () => {
      const consoleSpy = jest.spyOn(console, 'log').mockImplementation(() => {});
      render(<MockEmployeeManagement />);

      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
      });

      const exportButton = screen.getByRole('button', { name: /export/i });
      await userEvent.click(exportButton);

      expect(consoleSpy).toHaveBeenCalledWith('Export functionality clicked');
      consoleSpy.mockRestore();
    });

    // TEST 8: Add Employee Button Functionality
    test('handles add employee button click', async () => {
      const consoleSpy = jest.spyOn(console, 'log').mockImplementation(() => {});
      render(<MockEmployeeManagement />);

      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
      });

      const addButton = screen.getByRole('button', { name: /add employee/i });
      await userEvent.click(addButton);

      expect(consoleSpy).toHaveBeenCalledWith('Add employee functionality clicked');
      consoleSpy.mockRestore();
    });

    // TEST 9: Clear Filters Functionality
    test('clears all filters when clear button is clicked', async () => {
      render(<MockEmployeeManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
      });

      // Set some filters first
      const searchInput = screen.getByPlaceholderText('Search by name or email...');
      await userEvent.type(searchInput, 'test');

      // Clear filters
      const clearButton = screen.getByText('Clear');
      await userEvent.click(clearButton);

      expect(searchInput).toHaveValue('');
    });
  });

  // =================================================================
  // GROUP 4: EMPTY STATES & ERROR HANDLING TESTS
  // =================================================================
  describe('Empty States & Error Handling Tests', () => {
    // TEST 10: Empty State Display
    test('displays empty state when no employees match filters', async () => {
      render(<MockEmployeeManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('John Doe')).toBeInTheDocument();
      });

      const searchInput = screen.getByPlaceholderText('Search by name or email...');
      await userEvent.type(searchInput, 'nonexistentemployee');

      expect(screen.getByText('No employees found')).toBeInTheDocument();
      expect(screen.getByText('Try adjusting your filters or search criteria')).toBeInTheDocument();
    });

    // TEST 11: Loading State Display
    test('displays loading state initially', () => {
      render(<MockEmployeeManagement />);

      expect(screen.getByText('Loading employees...')).toBeInTheDocument();
    });
  });
});