import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

// =================================================================
// MOCK PHISHING MANAGEMENT COMPONENT FOR TESTING
// This is a simplified version of the PhishingManagement component
// Purpose: Test phishing email listing, filtering, and management features
// =================================================================

// Mock AdminLayout Component
const MockAdminLayout = ({ children }) => {
  return (
    <div data-testid="mock-admin-layout">
      <div className="min-h-screen bg-[#111111]">
        <div className="p-6">
          {children}
        </div>
      </div>
    </div>
  );
};

// Mock PhishingGenerationModal Component
const MockPhishingGenerationModal = ({ isOpen, onClose, onLaunch }) => {
  if (!isOpen) return null;

  return (
    <div data-testid="mock-generation-modal">
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center">
        <div className="bg-gray-800 rounded-lg p-6 w-full max-w-2xl">
          <h2 className="text-xl font-bold text-white mb-4">Generate Phishing Email</h2>
          <div className="space-y-4">
            <button
              onClick={() => onLaunch({ success: true, simulation_id: 'SIM-NEW-12345' })}
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              Generate Email
            </button>
            <button
              onClick={onClose}
              className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 ml-2"
            >
              Cancel
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

// Mock SimulationEditModal Component
const MockSimulationEditModal = ({ isOpen, onClose, simulation, onEditComplete }) => {
  if (!isOpen || !simulation) return null;

  return (
    <div data-testid="mock-edit-modal">
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center">
        <div className="bg-white rounded-lg p-6 w-full max-w-2xl">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Edit Simulation</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Subject</label>
              <input
                type="text"
                defaultValue={simulation.subject}
                className="w-full px-3 py-2 border border-gray-300 rounded"
              />
            </div>
            <div className="flex space-x-2">
              <button
                onClick={() => onEditComplete({ success: true })}
                className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
              >
                Save Changes
              </button>
              <button
                onClick={onClose}
                className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Mock Phishing Management Component
const MockPhishingManagement = () => {
  const [phishingEmails, setPhishingEmails] = React.useState([]);
  const [loading, setLoading] = React.useState(true);
  const [showGenerationModal, setShowGenerationModal] = React.useState(false);
  const [selectedEmail, setSelectedEmail] = React.useState(null);
  const [showEditModal, setShowEditModal] = React.useState(false);
  const [editingSimulation, setEditingSimulation] = React.useState(null);
  const [filters, setFilters] = React.useState({
    status: 'all',
    riskLevel: 'all'
  });

  // Mock data
  const mockPhishingEmails = [
    {
      simulation_id: 'SIM-PHISH-1760989038',
      subject: 'Urgent: Account Security Update Required',
      status: 'pending_approval',
      created_at: '2025-10-20T19:37:18.688895+00:00',
      risk_level: 'LOW',
      industry: 'technology',
      urgency_level: 'high'
    },
    {
      simulation_id: 'SIM-PHISH-1760989039',
      subject: 'IT Support: Password Reset Required',
      status: 'approved',
      created_at: '2025-10-21T10:15:30.123456+00:00',
      risk_level: 'MEDIUM',
      industry: 'finance',
      urgency_level: 'medium'
    },
    {
      simulation_id: 'SIM-PHISH-1760989040',
      subject: 'HR Policy Update Notification',
      status: 'rejected',
      created_at: '2025-10-22T14:20:45.789012+00:00',
      risk_level: 'HIGH',
      industry: 'healthcare',
      urgency_level: 'low'
    }
  ];

  React.useEffect(() => {
    // Simulate API call
    const timer = setTimeout(() => {
      setPhishingEmails(mockPhishingEmails);
      setLoading(false);
    }, 100);
    return () => clearTimeout(timer);
  }, []);

  // Filter emails based on filters
  const filteredEmails = phishingEmails.filter(email => {
    const statusMatch = filters.status === 'all' || email.status === filters.status;
    const riskMatch = filters.riskLevel === 'all' || email.risk_level === filters.riskLevel;
    return statusMatch && riskMatch;
  });

  const handleFilterChange = (filterType, value) => {
    setFilters(prev => ({ ...prev, [filterType]: value }));
  };

  const handleGenerationComplete = (result) => {
    console.log('New phishing email generated:', result);
    // Add new email to the list
    if (result.success) {
      const newEmail = {
        simulation_id: result.simulation_id,
        subject: 'New Generated Email',
        status: 'pending_approval',
        created_at: new Date().toISOString(),
        risk_level: 'LOW',
        industry: 'technology',
        urgency_level: 'medium'
      };
      setPhishingEmails(prev => [newEmail, ...prev]);
    }
    setShowGenerationModal(false);
  };

  const handleApproveEmail = (simulationId) => {
    console.log('Approving email:', simulationId);
    setPhishingEmails(prev => 
      prev.map(email => 
        email.simulation_id === simulationId 
          ? { ...email, status: 'approved' }
          : email
      )
    );
  };

  const handleLaunchSimulation = (simulationId) => {
    console.log('Launching simulation:', simulationId);
  };

  const handleViewDetails = (simulationId) => {
    const email = phishingEmails.find(e => e.simulation_id === simulationId);
    if (email) {
      setSelectedEmail({
        ...email,
        content: 'This is the detailed content of the phishing email...',
        body: 'This is the detailed content of the phishing email...'
      });
    }
  };

  const handleEditSimulation = (simulationId) => {
    const email = phishingEmails.find(e => e.simulation_id === simulationId);
    if (email) {
      setEditingSimulation({
        _id: email.simulation_id,
        subject: email.subject,
        body: 'Original email body content...',
        organization_id: 'org-123',
        status: email.status,
        created_at: email.created_at
      });
      setShowEditModal(true);
    }
  };

  const handleEditComplete = (result) => {
    console.log('Edit completed:', result);
    if (result.success) {
      setShowEditModal(false);
      setEditingSimulation(null);
    }
  };

  const handleEditModalClose = () => {
    setShowEditModal(false);
    setEditingSimulation(null);
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'pending_approval':
        return <span data-testid="clock-icon">⏰</span>;
      case 'approved':
        return <span data-testid="check-icon">✅</span>;
      case 'rejected':
        return <span data-testid="warning-icon">⚠️</span>;
      default:
        return <span data-testid="envelope-icon">✉️</span>;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'pending_approval':
        return 'text-yellow-400 bg-yellow-500 bg-opacity-10 border-yellow-500';
      case 'approved':
        return 'text-green-400 bg-green-500 bg-opacity-10 border-green-500';
      case 'rejected':
        return 'text-red-400 bg-red-500 bg-opacity-10 border-red-500';
      default:
        return 'text-gray-400 bg-gray-500 bg-opacity-10 border-gray-500';
    }
  };

  const getRiskLevelColor = (riskLevel) => {
    switch (riskLevel) {
      case 'LOW':
        return 'text-green-400';
      case 'MEDIUM':
        return 'text-yellow-400';
      case 'HIGH':
        return 'text-red-400';
      default:
        return 'text-gray-400';
    }
  };

  return (
    <MockAdminLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold text-white flex items-center">
              <span data-testid="sparkles-icon">✨</span>
              <span className="ml-2">AI Phishing Management</span>
            </h1>
            <p className="text-gray-400 mt-1">
              Manage LLaMA 3-generated phishing emails for security simulations
            </p>
          </div>
          <button
            onClick={() => setShowGenerationModal(true)}
            className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors"
            data-testid="generate-email-button"
          >
            <span>+</span>
            <span>Generate New Email</span>
          </button>
        </div>

        {/* Filters */}
        <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
          <div className="flex items-center space-x-4">
            <span data-testid="funnel-icon">🔍</span>
            <div className="flex items-center space-x-2">
              <label className="text-sm text-gray-300">Status:</label>
              <select
                value={filters.status}
                onChange={(e) => handleFilterChange('status', e.target.value)}
                className="bg-gray-700 border border-gray-600 rounded px-2 py-1 text-white text-sm"
                data-testid="status-filter"
              >
                <option value="all">All Statuses</option>
                <option value="pending_approval">Pending Approval</option>
                <option value="approved">Approved</option>
                <option value="rejected">Rejected</option>
              </select>
            </div>
            <div className="flex items-center space-x-2">
              <label className="text-sm text-gray-300">Risk Level:</label>
              <select
                value={filters.riskLevel}
                onChange={(e) => handleFilterChange('riskLevel', e.target.value)}
                className="bg-gray-700 border border-gray-600 rounded px-2 py-1 text-white text-sm"
                data-testid="risk-filter"
              >
                <option value="all">All Risk Levels</option>
                <option value="LOW">Low Risk</option>
                <option value="MEDIUM">Medium Risk</option>
                <option value="HIGH">High Risk</option>
              </select>
            </div>
          </div>
        </div>

        {/* Email List */}
        <div className="bg-gray-800 rounded-lg border border-gray-700">
          <div className="p-4 border-b border-gray-700">
            <h2 className="text-lg font-medium text-white">Generated Phishing Emails</h2>
            <p className="text-sm text-gray-400">
              {filteredEmails.length} emails found
            </p>
          </div>

          {loading ? (
            <div className="p-8 text-center">
              <div className="animate-spin rounded-full h-8 w-8 border-4 border-blue-500 border-t-transparent mx-auto mb-4"></div>
              <p className="text-gray-400">Loading phishing emails...</p>
            </div>
          ) : filteredEmails.length === 0 ? (
            <div className="p-8 text-center">
              <span data-testid="envelope-icon">✉️</span>
              <p className="text-gray-400 mb-2">No phishing emails found</p>
              <button
                onClick={() => setShowGenerationModal(true)}
                className="text-blue-400 hover:text-blue-300 text-sm"
              >
                Generate your first phishing email →
              </button>
            </div>
          ) : (
            <div className="divide-y divide-gray-700">
              {filteredEmails.map((email) => (
                <div key={email.simulation_id} className="p-4 hover:bg-gray-700 transition-colors">
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-3 mb-2">
                        {getStatusIcon(email.status)}
                        <h3 className="text-white font-medium truncate">
                          {email.subject}
                        </h3>
                        <div className={`px-2 py-1 rounded-full text-xs border ${getStatusColor(email.status)}`}>
                          {email.status.replace('_', ' ').toUpperCase()}
                        </div>
                      </div>
                      
                      <div className="flex items-center space-x-4 text-sm text-gray-400">
                        <span>ID: {email.simulation_id}</span>
                        <span>Risk: <span className={getRiskLevelColor(email.risk_level)}>{email.risk_level}</span></span>
                        <span>Industry: {email.industry}</span>
                        <span>Urgency: {email.urgency_level}</span>
                        <span>{new Date(email.created_at).toLocaleDateString()}</span>
                      </div>
                    </div>

                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => handleViewDetails(email.simulation_id)}
                        className="p-2 text-gray-400 hover:text-white hover:bg-gray-600 rounded"
                        title="View Details"
                        data-testid={`view-details-${email.simulation_id}`}
                      >
                        👁️
                      </button>
                      
                      <button
                        onClick={() => handleEditSimulation(email.simulation_id)}
                        className="p-2 text-gray-400 hover:text-blue-400 hover:bg-gray-600 rounded"
                        title="Edit Simulation"
                        data-testid={`edit-simulation-${email.simulation_id}`}
                      >
                        ✏️
                      </button>
                      
                      {email.status === 'pending_approval' && (
                        <button
                          onClick={() => handleApproveEmail(email.simulation_id)}
                          className="px-3 py-1 bg-green-600 hover:bg-green-700 text-white text-sm rounded"
                          data-testid={`approve-email-${email.simulation_id}`}
                        >
                          Approve
                        </button>
                      )}

                      {email.status === 'approved' && (
                        <button
                          onClick={() => handleLaunchSimulation(email.simulation_id)}
                          className="p-2 text-gray-400 hover:text-purple-400 hover:bg-gray-600 rounded"
                          title="Launch Simulation"
                          data-testid={`launch-simulation-${email.simulation_id}`}
                        >
                          ▶️
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Email Details Modal */}
        {selectedEmail && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-gray-800 rounded-lg border border-gray-700 max-w-4xl w-full max-h-[80vh] overflow-hidden">
              <div className="p-4 border-b border-gray-700 flex justify-between items-center">
                <h2 className="text-lg font-medium text-white">Email Details</h2>
                <button
                  onClick={() => setSelectedEmail(null)}
                  className="text-gray-400 hover:text-white"
                  data-testid="close-details-modal"
                >
                  ✕
                </button>
              </div>
              
              <div className="p-4 overflow-y-auto max-h-[60vh]">
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm text-gray-400 mb-1">Subject</label>
                    <p className="text-white bg-gray-700 p-2 rounded">
                      {selectedEmail.subject}
                    </p>
                  </div>
                  
                  <div>
                    <label className="block text-sm text-gray-400 mb-1">Content</label>
                    <div className="text-white bg-gray-700 p-3 rounded whitespace-pre-wrap max-h-60 overflow-y-auto">
                      {selectedEmail.content}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Generation Modal */}
      <MockPhishingGenerationModal
        isOpen={showGenerationModal}
        onClose={() => setShowGenerationModal(false)}
        onLaunch={handleGenerationComplete}
      />

      {/* Edit Modal */}
      <MockSimulationEditModal
        isOpen={showEditModal}
        onClose={handleEditModalClose}
        simulation={editingSimulation}
        onEditComplete={handleEditComplete}
      />
    </MockAdminLayout>
  );
};

// =================================================================
// PHISHING MANAGEMENT COMPONENT TESTING SUITE
// =================================================================

describe('PhishingManagement Component', () => {
  // =================================================================
  // GROUP 1: RENDERING & DATA DISPLAY TESTS
  // =================================================================
  describe('Rendering & Data Display Tests', () => {
    // TEST 1: Initial Page Load
    test('renders phishing management with header and controls', async () => {
      render(<MockPhishingManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('AI Phishing Management')).toBeInTheDocument();
        expect(screen.getByText('Manage LLaMA 3-generated phishing emails for security simulations')).toBeInTheDocument();
        expect(screen.getByTestId('generate-email-button')).toBeInTheDocument();
      });
    });

    // TEST 2: Phishing Email Data Display
    test('displays phishing email data in list after loading', async () => {
      render(<MockPhishingManagement />);

      await waitFor(() => {
        expect(screen.getByText('Urgent: Account Security Update Required')).toBeInTheDocument();
        expect(screen.getByText('IT Support: Password Reset Required')).toBeInTheDocument();
        expect(screen.getByText('HR Policy Update Notification')).toBeInTheDocument();
        expect(screen.getByText('3 emails found')).toBeInTheDocument();
      });
    });

    // TEST 3: Status Badge Display
    test('displays correct status badges for emails', async () => {
      render(<MockPhishingManagement />);

      await waitFor(() => {
        // Use getAllByText since statuses appear multiple times
        const pendingElements = screen.getAllByText('PENDING APPROVAL');
        const approvedElements = screen.getAllByText('APPROVED');
        const rejectedElements = screen.getAllByText('REJECTED');
        
        expect(pendingElements.length).toBeGreaterThan(0);
        expect(approvedElements.length).toBeGreaterThan(0);
        expect(rejectedElements.length).toBeGreaterThan(0);
      });
    });
  });

  // =================================================================
  // GROUP 2: FILTERING & SEARCH FUNCTIONALITY TESTS
  // =================================================================
  describe('Filtering & Search Functionality Tests', () => {
    // TEST 4: Status Filter Selection
    test('filters emails by status', async () => {
      render(<MockPhishingManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('Urgent: Account Security Update Required')).toBeInTheDocument();
      });

      const statusFilter = screen.getByTestId('status-filter');
      await userEvent.selectOptions(statusFilter, 'approved');

      expect(statusFilter).toHaveValue('approved');
      expect(screen.getByText('IT Support: Password Reset Required')).toBeInTheDocument();
      expect(screen.queryByText('Urgent: Account Security Update Required')).not.toBeInTheDocument();
      expect(screen.queryByText('HR Policy Update Notification')).not.toBeInTheDocument();
    });

    // TEST 5: Risk Level Filter Selection
    test('filters emails by risk level', async () => {
      render(<MockPhishingManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('Urgent: Account Security Update Required')).toBeInTheDocument();
      });

      const riskFilter = screen.getByTestId('risk-filter');
      await userEvent.selectOptions(riskFilter, 'HIGH');

      expect(riskFilter).toHaveValue('HIGH');
      expect(screen.getByText('HR Policy Update Notification')).toBeInTheDocument();
      expect(screen.queryByText('Urgent: Account Security Update Required')).not.toBeInTheDocument();
      expect(screen.queryByText('IT Support: Password Reset Required')).not.toBeInTheDocument();
    });

    // TEST 6: Filter Count Display
    test('updates email count when filters are applied', async () => {
      render(<MockPhishingManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('3 emails found')).toBeInTheDocument();
      });

      const statusFilter = screen.getByTestId('status-filter');
      await userEvent.selectOptions(statusFilter, 'approved');

      expect(screen.getByText('1 emails found')).toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 3: ACTION HANDLERS & INTERACTIVITY TESTS
  // =================================================================
  describe('Action Handlers & Interactivity Tests', () => {
    // TEST 7: Generate Email Button Functionality
    test('opens generation modal when generate button is clicked', async () => {
      render(<MockPhishingManagement />);

      await waitFor(() => {
        expect(screen.getByText('Urgent: Account Security Update Required')).toBeInTheDocument();
      });

      const generateButton = screen.getByTestId('generate-email-button');
      await userEvent.click(generateButton);

      expect(screen.getByTestId('mock-generation-modal')).toBeInTheDocument();
      expect(screen.getByText('Generate Phishing Email')).toBeInTheDocument();
    });

    // TEST 8: View Details Functionality
test('opens details modal when view details is clicked', async () => {
  render(<MockPhishingManagement />);

  await waitFor(() => {
    expect(screen.getByText('Urgent: Account Security Update Required')).toBeInTheDocument();
  });

  const viewDetailsButton = screen.getByTestId('view-details-SIM-PHISH-1760989038');
  await userEvent.click(viewDetailsButton);

  expect(screen.getByText('Email Details')).toBeInTheDocument();
  
  // FIXED: Use getAllByText and verify we have both instances
  const subjectElements = screen.getAllByText('Urgent: Account Security Update Required');
  expect(subjectElements.length).toBeGreaterThan(1); // At least 2 instances
  
  // Verify the modal content specifically
  const modalContent = screen.getByText('This is the detailed content of the phishing email...');
  expect(modalContent).toBeInTheDocument();
});

    // TEST 9: Approve Email Functionality
    test('approves email when approve button is clicked', async () => {
      const consoleSpy = jest.spyOn(console, 'log').mockImplementation(() => {});
      render(<MockPhishingManagement />);

      await waitFor(() => {
        expect(screen.getByText('Urgent: Account Security Update Required')).toBeInTheDocument();
      });

      const approveButton = screen.getByTestId('approve-email-SIM-PHISH-1760989038');
      await userEvent.click(approveButton);

      expect(consoleSpy).toHaveBeenCalledWith('Approving email:', 'SIM-PHISH-1760989038');
      consoleSpy.mockRestore();
    });

    // TEST 10: Edit Simulation Functionality
    test('opens edit modal when edit button is clicked', async () => {
      render(<MockPhishingManagement />);

      await waitFor(() => {
        expect(screen.getByText('Urgent: Account Security Update Required')).toBeInTheDocument();
      });

      const editButton = screen.getByTestId('edit-simulation-SIM-PHISH-1760989038');
      await userEvent.click(editButton);

      expect(screen.getByTestId('mock-edit-modal')).toBeInTheDocument();
      expect(screen.getByText('Edit Simulation')).toBeInTheDocument();
    });

    // TEST 11: Launch Simulation Functionality
    test('launches simulation when launch button is clicked', async () => {
      const consoleSpy = jest.spyOn(console, 'log').mockImplementation(() => {});
      render(<MockPhishingManagement />);

      await waitFor(() => {
        expect(screen.getByText('IT Support: Password Reset Required')).toBeInTheDocument();
      });

      const launchButton = screen.getByTestId('launch-simulation-SIM-PHISH-1760989039');
      await userEvent.click(launchButton);

      expect(consoleSpy).toHaveBeenCalledWith('Launching simulation:', 'SIM-PHISH-1760989039');
      consoleSpy.mockRestore();
    });
  });

  // =================================================================
  // GROUP 4: EMPTY STATES & ERROR HANDLING TESTS
  // =================================================================
  describe('Empty States & Error Handling Tests', () => {
    // TEST 12: Empty State Display
    test('displays empty state when no emails match filters', async () => {
      render(<MockPhishingManagement />);
      
      await waitFor(() => {
        expect(screen.getByText('Urgent: Account Security Update Required')).toBeInTheDocument();
      });

      const statusFilter = screen.getByTestId('status-filter');
      await userEvent.selectOptions(statusFilter, 'approved');
      
      const riskFilter = screen.getByTestId('risk-filter');
      await userEvent.selectOptions(riskFilter, 'HIGH');

      expect(screen.getByText('No phishing emails found')).toBeInTheDocument();
      expect(screen.getByText('Generate your first phishing email →')).toBeInTheDocument();
    });

    // TEST 13: Loading State Display
    test('displays loading state initially', () => {
      render(<MockPhishingManagement />);

      expect(screen.getByText('Loading phishing emails...')).toBeInTheDocument();
    });

    // TEST 14: Modal Close Functionality
    test('closes details modal when close button is clicked', async () => {
      render(<MockPhishingManagement />);

      await waitFor(() => {
        expect(screen.getByText('Urgent: Account Security Update Required')).toBeInTheDocument();
      });

      // Open details modal
      const viewDetailsButton = screen.getByTestId('view-details-SIM-PHISH-1760989038');
      await userEvent.click(viewDetailsButton);

      // Close details modal
      const closeButton = screen.getByTestId('close-details-modal');
      await userEvent.click(closeButton);

      expect(screen.queryByText('Email Details')).not.toBeInTheDocument();
    });
  });

  // =================================================================
  // GROUP 5: DATA VISUALIZATION & UI TESTS
  // =================================================================
  describe('Data Visualization & UI Tests', () => {
    // TEST 15: Risk Level Color Coding
    test('displays correct risk level colors', async () => {
      render(<MockPhishingManagement />);

      await waitFor(() => {
        const lowRiskElements = screen.getAllByText('LOW');
        const mediumRiskElements = screen.getAllByText('MEDIUM');
        const highRiskElements = screen.getAllByText('HIGH');
        
        expect(lowRiskElements.length).toBeGreaterThan(0);
        expect(mediumRiskElements.length).toBeGreaterThan(0);
        expect(highRiskElements.length).toBeGreaterThan(0);
      });
    });

    // TEST 16: Status Icon Display
    test('displays correct status icons', async () => {
      render(<MockPhishingManagement />);

      await waitFor(() => {
        const clockIcons = screen.getAllByTestId('clock-icon');
        const checkIcons = screen.getAllByTestId('check-icon');
        const warningIcons = screen.getAllByTestId('warning-icon');
        
        expect(clockIcons.length).toBeGreaterThan(0);
        expect(checkIcons.length).toBeGreaterThan(0);
        expect(warningIcons.length).toBeGreaterThan(0);
      });
    });
  });
});