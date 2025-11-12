import React, { useState, useEffect } from 'react';
import AdminLayout from '../../components/layout/AdminLayout';
import PhishingGenerationModal from '../../components/admin/modals/PhishingGenerationModal';
import SimulationEditModal from '../../components/admin/modals/SimulationEditModal';
import SimulationLaunchModal from '../../components/admin/modals/SimulationLaunchModal';
import DeleteModal from '../../components/DeleteModal';
import phishingService from '../../services/phishingService';
import { toast } from 'react-hot-toast';
import { 
  PlusIcon,
  EyeIcon,
  CheckCircleIcon,
  ClockIcon,
  ExclamationTriangleIcon,
  EnvelopeIcon,
  SparklesIcon,
  FunnelIcon,
  PencilIcon,
  PlayIcon,
  TrashIcon
} from '@heroicons/react/24/outline';

const PhishingManagement = () => {
  const [phishingEmails, setPhishingEmails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showGenerationModal, setShowGenerationModal] = useState(false);
  const [selectedEmail, setSelectedEmail] = useState(null);
  const [showEditModal, setShowEditModal] = useState(false);
  const [editingSimulation, setEditingSimulation] = useState(null);
  const [editLoading, setEditLoading] = useState(false);
  const [showLaunchModal, setShowLaunchModal] = useState(false);
  const [launchingSimulation, setLaunchingSimulation] = useState(null);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [deletingSimulation, setDeletingSimulation] = useState(null);
  const [deleteLoading, setDeleteLoading] = useState(false);
  const [filters, setFilters] = useState({
    status: 'all',
    riskLevel: 'all'
  });

  useEffect(() => {
    loadPhishingEmails();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const loadPhishingEmails = async () => {
    setLoading(true);
    try {
      const result = await phishingService.getPhishingEmails(filters);
      if (result.success) {
        // Backend returns: { success: true, phishing_emails: [...], total_count: N }
        const emailsData = result.data.phishing_emails || result.data.results || result.data || [];
        
        // Process emails to ensure correct status mapping
        const processedEmails = (Array.isArray(emailsData) ? emailsData : []).map(email => {
          // If email already has a status, keep it, otherwise derive from simulation data
          if (!email.status && email._original) {
            email.status = getSimulationStatus(email._original);
          } else if (!email.status) {
            // Enhanced fallback status determination for emails without _original data
            // Check for sent status first (most specific)
            if (email.sentAt || (email.generationData && email.generationData.status === 'sent')) {
              email.status = 'sent';
            } else if (email.approved || (email.generationData && email.generationData.approved)) {
              email.status = 'approved';
            } else {
              email.status = 'pending_approval';
            }
          }
          return email;
        });
        
        setPhishingEmails(processedEmails);
      } else {
        console.error('Failed to load phishing emails:', result.error);
        // For demo purposes, use mock data if API fails
        setPhishingEmails([
          {
            simulation_id: 'SIM-PHISH-1760989038',
            subject: 'Urgent: Account Security Update Required',
            status: 'pending_approval',
            created_at: '2025-10-20T19:37:18.688895+00:00',
            urgency_level: 'high',
            industry: 'technology'
          }
        ]);
      }
    } catch (error) {
      console.error('Error loading phishing emails:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerationComplete = (result) => {
    console.log('New phishing email generated:', result);
    loadPhishingEmails(); // Refresh the list
  };

  const handleApproveEmail = async (simulationId) => {
    const result = await phishingService.approvePhishingEmail(simulationId);
    if (result.success) {
      loadPhishingEmails(); // Refresh the list
    } else {
      alert(`Failed to approve: ${result.message}`);
    }
  };

  const handleLaunchSimulation = (simulationId) => {
    // Find the simulation data
    const simulation = phishingEmails.find(email => email.simulation_id === simulationId);
    setLaunchingSimulation(simulation);
    setShowLaunchModal(true);
  };

  const handleLaunchComplete = async (launchData) => {
    try {
      setLoading(true);
      
      // Get email content for VPS integration
      const emailResult = await phishingService.getPhishingEmail(launchingSimulation?.simulation_id);
      
      // Use the launch data from the modal
      const launchParams = {
        simulationId: launchingSimulation?.simulation_id,
        ...launchData
      };
      
      // Pass email content for Phase 6 VPS integration
      const simulationData = emailResult.success ? emailResult.data : launchingSimulation;
      
      const result = await phishingService.launchSimulation(launchParams, simulationData);
      if (result.success) {
        // Enhanced success message for VPS campaigns
        const successMessage = result.vps_campaign_id 
          ? `✉️ Email sent via VPS! Campaign ID: ${result.vps_campaign_id}. Status will update to "SENT" in a few seconds...`
          : 'Simulation launched successfully!';
          
        toast.success(successMessage, { duration: 5000 });
        
        // Log VPS analytics if available
        if (result.vps_request_id) {
          console.log('VPS Campaign Analytics:', {
            campaign_id: result.vps_campaign_id,
            request_id: result.vps_request_id,
            recipients_sent: result.recipients_sent,
            analytics: result.analytics
          });
        }
        
        loadPhishingEmails(); // Immediate refresh
        setShowLaunchModal(false);
        setLaunchingSimulation(null);
        
        // Additional refresh after 3 seconds to catch VPS callback status updates
        setTimeout(() => {
          loadPhishingEmails();
          console.log('🔄 Auto-refresh after campaign launch to catch VPS status updates');
        }, 3000);
      } else {
        toast.error(result.message || 'Failed to launch simulation');
      }
    } catch (error) {
      console.error('Error launching simulation:', error);
      toast.error('Failed to launch simulation');
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetails = async (simulationId) => {
    const result = await phishingService.getPhishingEmailDetails(simulationId);
    if (result.success) {
      // Transform the nested backend response to the flat structure expected by the UI
      const simulation = result.data.simulation;
      const generatedContent = simulation?.generationData?.generatedContent || {};
      
      console.log('Simulation data for details view:', simulation);
      console.log('Generated content:', generatedContent);
      console.log('Sanitization report:', simulation?.generationData?.sanitizationReport);
      
      // Try multiple possible locations for urgency level
      const urgencyLevel = simulation?.generationData?.sanitizationReport?.urgency_level 
        || generatedContent?.metadata?.urgency_level
        || simulation?.urgency_level
        || 'MEDIUM'; // Default fallback
      
      console.log('Extracted urgency level:', urgencyLevel);
      
      const transformedEmail = {
        simulation_id: simulation?.simulationID || simulationId,
        subject: generatedContent.subject || 'No subject available',
        body: generatedContent.body || 'No content available',
        content: generatedContent.body || 'No content available',
        status: getSimulationStatus(simulation),
        urgency_level: urgencyLevel,
        industry: generatedContent.metadata?.industry || simulation?.templateType || 'Unknown',
        created_at: simulation?.createdAt || new Date().toISOString(),
        // Include original nested data for debugging
        _original: simulation
      };
      
      setSelectedEmail(transformedEmail);
    } else {
      alert(`Failed to load details: ${result.message}`);
    }
  };

  const handleEditSimulation = async (simulationId) => {
    setEditLoading(true);
    try {
      const result = await phishingService.getPhishingEmailDetails(simulationId);
      if (result.success) {
        const simulation = result.data.simulation;
        const generatedContent = simulation?.generationData?.generatedContent || {};
        
        const editableSimulation = {
          _id: simulation?.simulationID || simulationId,
          subject: generatedContent.subject || '',
          body: generatedContent.body || '',
          organization_id: simulation?.organizationID || '',
          status: getSimulationStatus(simulation),
          created_at: simulation?.createdAt || new Date().toISOString(),
          // Include original nested data for reference
          _original: simulation
        };
        
        setEditingSimulation(editableSimulation);
        setShowEditModal(true);
      } else {
        toast.error(`Failed to load simulation details: ${result.message}`);
      }
    } catch (error) {
      console.error('Error loading simulation for edit:', error);
      toast.error('Failed to load simulation details');
    } finally {
      setEditLoading(false);
    }
  };

  const handleEditComplete = async (result) => {
    if (result.success) {
      toast.success('Simulation updated successfully');
      setShowEditModal(false);
      setEditingSimulation(null);
      loadPhishingEmails(); // Refresh the list
    } else {
      toast.error(`Failed to update simulation: ${result.message || result.error}`);
    }
  };

  const handleEditModalClose = () => {
    setShowEditModal(false);
    setEditingSimulation(null);
  };

  const handleDeleteSimulation = (simulationId) => {
    const simulation = phishingEmails.find(email => email.simulation_id === simulationId);
    setDeletingSimulation(simulation);
    setShowDeleteModal(true);
  };

  const handleDeleteConfirm = async () => {
    if (!deletingSimulation) return;
    
    setDeleteLoading(true);
    try {
      const result = await phishingService.deleteSimulation(deletingSimulation.simulation_id);
      if (result.success) {
        toast.success('Simulation deleted successfully');
        setShowDeleteModal(false);
        setDeletingSimulation(null);
        loadPhishingEmails(); // Refresh the list
      } else {
        toast.error(result.message || 'Failed to delete simulation');
      }
    } catch (error) {
      console.error('Error deleting simulation:', error);
      toast.error('Failed to delete simulation');
    } finally {
      setDeleteLoading(false);
    }
  };

  const handleDeleteModalClose = () => {
    if (!deleteLoading) {
      setShowDeleteModal(false);
      setDeletingSimulation(null);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'pending_approval':
        return <ClockIcon className="w-5 h-5 text-yellow-400" />;
      case 'approved':
        return <CheckCircleIcon className="w-5 h-5 text-blue-400" />;
      case 'sent':
        return <EnvelopeIcon className="w-5 h-5 text-green-400" />;
      case 'rejected':
        return <ExclamationTriangleIcon className="w-5 h-5 text-red-400" />;
      default:
        return <EnvelopeIcon className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'pending_approval':
        return 'text-yellow-400 bg-yellow-500 bg-opacity-10 border-yellow-500';
      case 'approved':
        return 'text-blue-400 bg-blue-500 bg-opacity-10 border-blue-500';
      case 'sent':
        return 'text-green-400 bg-green-500 bg-opacity-10 border-green-500';
      case 'rejected':
        return 'text-red-400 bg-red-500 bg-opacity-10 border-red-500';
      default:
        return 'text-gray-400 bg-gray-500 bg-opacity-10 border-gray-500';
    }
  };

  // Helper function to determine simulation status from backend data
  const getSimulationStatus = (simulation) => {
    const generationData = simulation?.generationData || {};
    
    // Check if simulation has been sent (multiple ways to detect)
    if (generationData.status === 'sent' || 
        generationData.sentAt || 
        simulation?.sentAt ||
        (generationData.vpsMetadata && generationData.vpsMetadata.status === 'completed')) {
      return 'sent';
    }
    
    // Check if simulation is approved
    if (generationData.approved === true || simulation?.approved === true) {
      return 'approved';
    }
    
    // Default to pending approval
    return 'pending_approval';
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

  const filteredEmails = Array.isArray(phishingEmails) ? phishingEmails.filter(email => {
    const statusMatch = filters.status === 'all' || email.status === filters.status;
    const riskMatch = filters.riskLevel === 'all' || email.urgency_level === filters.riskLevel;
    return statusMatch && riskMatch;
  }) : [];

  return (
    <AdminLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-bold text-white flex items-center">
              <SparklesIcon className="w-6 h-6 mr-2 text-blue-400" />
              AI Phishing Management
            </h1>
            <p className="text-gray-400 mt-1">
              Manage LLaMA 3-generated phishing emails for security simulations
            </p>
          </div>
          <div className="flex items-center space-x-3">
            <button
              onClick={loadPhishingEmails}
              className="flex items-center space-x-2 px-3 py-2 bg-gray-600 hover:bg-gray-700 text-white rounded-lg font-medium transition-colors"
              title="Refresh to check for status updates"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              <span>Refresh</span>
            </button>
            <button
              onClick={() => setShowGenerationModal(true)}
              className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors"
            >
              <PlusIcon className="w-4 h-4" />
              <span>Generate New Email</span>
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-gray-800 rounded-lg p-4 border border-gray-700">
          <div className="flex items-center space-x-4">
            <FunnelIcon className="w-5 h-5 text-gray-400" />
            <div className="flex items-center space-x-2">
              <label className="text-sm text-gray-300">Status:</label>
              <select
                value={filters.status}
                onChange={(e) => setFilters(prev => ({ ...prev, status: e.target.value }))}
                className="bg-gray-700 border border-gray-600 rounded px-2 py-1 text-white text-sm"
              >
                <option value="all">All Statuses</option>
                <option value="pending_approval">Pending Approval</option>
                <option value="approved">Approved</option>
                <option value="sent">Sent</option>
                <option value="rejected">Rejected</option>
              </select>
            </div>
            <div className="flex items-center space-x-2">
              <label className="text-sm text-gray-300">Risk Level:</label>
              <select
                value={filters.riskLevel}
                onChange={(e) => setFilters(prev => ({ ...prev, riskLevel: e.target.value }))}
                className="bg-gray-700 border border-gray-600 rounded px-2 py-1 text-white text-sm"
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
              <EnvelopeIcon className="w-12 h-12 text-gray-600 mx-auto mb-4" />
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
                          {email.subject || 'Untitled Email'}
                        </h3>
                        <div className={`px-2 py-1 rounded-full text-xs border ${getStatusColor(email.status)}`}>
                          {email.status?.replace('_', ' ').toUpperCase() || 'UNKNOWN'}
                        </div>
                      </div>
                      
                      <div className="flex items-center space-x-4 text-sm text-gray-400">
                        <span>ID: {email.simulation_id}</span>
                        <span>Urgency: <span className={getRiskLevelColor(email.urgency_level)}>{email.urgency_level}</span></span>
                        <span>Industry: {email.industry}</span>
                        <span>{new Date(email.created_at).toLocaleDateString()}</span>
                        {email.is_edited && (
                          <span className="flex items-center text-blue-400">
                            <PencilIcon className="w-3 h-3 mr-1" />
                            Edited
                          </span>
                        )}
                      </div>
                    </div>

                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => handleViewDetails(email.simulation_id)}
                        className="p-2 text-gray-400 hover:text-white hover:bg-gray-600 rounded"
                        title="View Details"
                      >
                        <EyeIcon className="w-4 h-4" />
                      </button>
                      
                      <button
                        onClick={() => handleEditSimulation(email.simulation_id)}
                        className="p-2 text-gray-400 hover:text-blue-400 hover:bg-gray-600 rounded"
                        title="Edit Simulation"
                        disabled={editLoading}
                      >
                        <PencilIcon className="w-4 h-4" />
                      </button>
                      
                      <button
                        onClick={() => handleDeleteSimulation(email.simulation_id)}
                        className="p-2 text-gray-400 hover:text-red-400 hover:bg-gray-600 rounded"
                        title="Delete Simulation"
                        disabled={deleteLoading}
                      >
                        <TrashIcon className="w-4 h-4" />
                      </button>
                      
                      {email.status === 'pending_approval' && (
                        <button
                          onClick={() => handleApproveEmail(email.simulation_id)}
                          className="px-3 py-1 bg-green-600 hover:bg-green-700 text-white text-sm rounded"
                        >
                          Approve
                        </button>
                      )}

                      {(email.status === 'approved' || email.status === 'sent') && (
                        <button
                          onClick={() => handleLaunchSimulation(email.simulation_id)}
                          className="p-2 text-gray-400 hover:text-purple-400 hover:bg-gray-600 rounded"
                          title="Launch Simulation"
                          disabled={loading}
                        >
                          <PlayIcon className="w-4 h-4" />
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
                >
                  ✕
                </button>
              </div>
              
              <div className="p-4 overflow-y-auto max-h-[60vh]">
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm text-gray-400 mb-1">Subject</label>
                    <p className="text-white bg-gray-700 p-2 rounded">
                      {selectedEmail?.subject || 'No subject available'}
                    </p>
                  </div>
                  
                  <div>
                    <label className="block text-sm text-gray-400 mb-1">Content</label>
                    <div className="text-white bg-gray-700 p-3 rounded whitespace-pre-wrap max-h-60 overflow-y-auto">
                      {selectedEmail?.content || selectedEmail?.body || 'No content available'}
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm text-gray-400 mb-1">Status</label>
                      <p className="text-white">{selectedEmail?.status || 'Unknown'}</p>
                    </div>
                    <div>
                      <label className="block text-sm text-gray-400 mb-1">Urgency Level</label>
                      <p className={getRiskLevelColor(selectedEmail?.urgency_level)}>
                        {selectedEmail?.urgency_level || 'Unknown'}
                      </p>
                    </div>
                    <div>
                      <label className="block text-sm text-gray-400 mb-1">Industry</label>
                      <p className="text-white">{selectedEmail?.industry || 'Unknown'}</p>
                    </div>
                    <div>
                      <label className="block text-sm text-gray-400 mb-1">Created</label>
                      <p className="text-white">
                        {selectedEmail?.created_at ? new Date(selectedEmail.created_at).toLocaleString() : 'Unknown'}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Generation Modal */}
      <PhishingGenerationModal
        isOpen={showGenerationModal}
        onClose={() => setShowGenerationModal(false)}
        onLaunch={handleGenerationComplete}
      />

      {/* Edit Modal */}
      <SimulationEditModal
        isOpen={showEditModal}
        onClose={handleEditModalClose}
        simulation={editingSimulation}
        onEditComplete={handleEditComplete}
      />

      {/* Launch Modal */}
      <SimulationLaunchModal
        isOpen={showLaunchModal}
        onClose={() => {
          setShowLaunchModal(false);
          setLaunchingSimulation(null);
        }}
        onLaunch={handleLaunchComplete}
        simulation={launchingSimulation}
      />

      {/* Delete Modal */}
      <DeleteModal
        isOpen={showDeleteModal}
        onClose={handleDeleteModalClose}
        onConfirm={handleDeleteConfirm}
        title="Delete Simulation"
        message={`Are you sure you want to delete the simulation "${deletingSimulation?.subject || 'Untitled Email'}"? This action cannot be undone and will permanently remove the simulation from the database.`}
        isLoading={deleteLoading}
      />
    </AdminLayout>
  );
};

export default PhishingManagement;