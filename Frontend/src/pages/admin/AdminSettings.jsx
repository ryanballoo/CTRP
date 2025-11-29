import React, { useState } from "react";
import AdminLayout from "../../components/layout/AdminLayout";
import CsvEmployeeUploadCard from "../../components/admin/cards/CsvEmployeeUploadCard";
import EmployeeManagement from "../../components/admin/EmployeeManagement";
import AdminAccountDeleteModal from "../../components/admin/modals/AdminAccountDeleteModal";
import { deleteAdminAccount } from "../../services/employeeService";
import { toast } from 'react-hot-toast';
import { useNavigate } from 'react-router-dom';
import { 
  UsersIcon,
  CogIcon,
  DocumentTextIcon,
  ShieldCheckIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';

function AdminSettings() {
  const [activeTab, setActiveTab] = useState('employee-management');
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [isDeletingAccount, setIsDeletingAccount] = useState(false);
  const navigate = useNavigate();

  // Admin account deletion handlers
  const handleDeleteAccount = () => {
    setShowDeleteModal(true);
  };

  const confirmDeleteAccount = async (confirmationText) => {
    try {
      setIsDeletingAccount(true);
      
      const response = await deleteAdminAccount(confirmationText);
      
      // Handle detailed backend response
      if (response.data) {
        const { cleanup_summary } = response.data;
        
        // Success message with details
        let successMessage = 'Admin account deleted successfully. Redirecting...';
        if (cleanup_summary) {
          const employeeCount = cleanup_summary.organization_employees_deleted || 0;
          if (employeeCount > 0) {
            successMessage = `Admin account and ${employeeCount} employee accounts deleted successfully. Redirecting...`;
          }
        }
        
        toast.success(successMessage);
      } else {
        // Fallback success message
        toast.success('Admin account deleted successfully. Redirecting...');
      }
      
      // Clear any stored authentication data
      localStorage.clear();
      sessionStorage.clear();
      
      // Redirect to login/landing page after a brief delay
      setTimeout(() => {
        navigate('/', { replace: true });
      }, 2000);
      
    } catch (error) {
      console.error('Delete admin account error:', error);
      
      // Enhanced error handling for backend validation errors
      let errorMessage = 'Failed to delete admin account. Please try again.';
      
      if (error.response?.data) {
        const errorData = error.response.data;
        
        if (errorData.details) {
          // Handle validation errors from backend
          if (errorData.details.confirmation) {
            errorMessage = 'Invalid confirmation text. Please type "DELETE_MY_ACCOUNT" exactly.';
          }
        } else if (errorData.message) {
          errorMessage = errorData.message;
        } else if (errorData.error) {
          errorMessage = errorData.error;
        }
      }
      
      toast.error(errorMessage);
      setIsDeletingAccount(false);
    }
  };

  const cancelDeleteAccount = () => {
    setShowDeleteModal(false);
  };

  const tabs = [
    {
      id: 'employee-management',
      name: 'Employee Management',
      icon: UsersIcon,
      description: 'Manage employee accounts and bulk operations'
    },
    {
      id: 'system-config',
      name: 'System Configuration',
      icon: CogIcon,
      description: 'Configure system-wide settings and preferences'
    },
    {
      id: 'security',
      name: 'Security Settings',
      icon: ShieldCheckIcon,
      description: 'Manage security policies and access controls'
    },
    {
      id: 'reports',
      name: 'Reports & Logs',
      icon: DocumentTextIcon,
      description: 'View system reports and audit logs'
    },
    {
      id: 'account-deletion',
      name: 'Account Deletion',
      icon: ExclamationTriangleIcon,
      description: 'Permanently delete admin account and all organizational data'
    }
  ];

  const renderTabContent = () => {
    switch (activeTab) {
      case 'employee-management':
        return (
          <div className="space-y-8">
            {/* Employee Directory Table */}
            <EmployeeManagement />
            
            {/* CSV Import Section */}
            <div className="border-t border-gray-700 pt-8">
              <div>
                <h3 className="text-xl font-semibold text-white mb-2">Bulk Employee Import</h3>
                <p className="text-gray-400 mb-4">
                  Upload a CSV file to create multiple employee accounts at once. 
                  The system will generate secure credentials and provide them for download.
                </p>
                <CsvEmployeeUploadCard />
              </div>
              
              <div className="mt-8 p-6 bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg border border-slate-600/20">
                <h4 className="text-lg font-semibold text-white mb-3">CSV Format Requirements</h4>
                <div className="text-gray-300 space-y-2">
                  <p><strong>Required columns:</strong> firstName, lastName, email, department</p>
                  <p><strong>Optional columns:</strong> username, password</p>
                  <p><strong>Notes:</strong></p>
                  <ul className="list-disc list-inside ml-4 space-y-1">
                    <li>If username is not provided, it will be auto-generated as firstname.lastname</li>
                    <li>If password is not provided, a secure password will be generated</li>
                    <li>Generated credentials will be available for download after import</li>
                    <li>All employees are automatically linked to your organization</li>
                  </ul>
                  <p><strong>Example:</strong></p>
                  <div className="mt-3 p-4 bg-gradient-to-r from-slate-900 to-slate-950 rounded border border-slate-600/20 font-mono text-sm">
                    firstName,lastName,email,department<br/>
                    John,Doe,john.doe@company.com,IT<br/>
                    Jane,Smith,jane.smith@company.com,HR
                  </div>
                </div>
              </div>
            </div>
          </div>
        );
      
      case 'system-config':
        return (
          <div className="space-y-6">
            <div className="p-6 bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg border border-slate-600/20">
              <h3 className="text-xl font-semibold text-white mb-4">System Configuration</h3>
              <p className="text-gray-400">System configuration options coming soon...</p>
            </div>
          </div>
        );
      
      case 'security':
        return (
          <div className="space-y-6">
            <div className="p-6 bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg border border-slate-600/20">
              <h3 className="text-xl font-semibold text-white mb-4">Security Settings</h3>
              <p className="text-gray-400">Security configuration options coming soon...</p>
            </div>
          </div>
        );
      
      case 'reports':
        return (
          <div className="space-y-6">
            <div className="p-6 bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg border border-slate-600/20">
              <h3 className="text-xl font-semibold text-white mb-4">Reports & Logs</h3>
              <p className="text-gray-400">Reporting and logging features coming soon...</p>
            </div>
          </div>
        );

      case 'account-deletion':
        return (
          <div className="space-y-6">
            {/* Warning Header */}
            <div className="bg-red-900/20 border-2 border-red-800/50 rounded-lg p-6">
              <div className="flex items-start space-x-4">
                <ExclamationTriangleIcon className="w-8 h-8 text-red-400 flex-shrink-0 mt-1" />
                <div>
                  <h3 className="text-xl font-bold text-red-300 mb-2">Danger Zone</h3>
                  <p className="text-red-200/90 text-sm leading-relaxed">
                    This section allows you to permanently delete your admin account and all associated 
                    organizational data. This action cannot be undone and will result in complete data loss.
                  </p>
                </div>
              </div>
            </div>

            {/* Account Deletion Section */}
            <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-lg p-8 border border-slate-600/20">
              <div className="space-y-6">
                <div>
                  <h3 className="text-2xl font-semibold text-white mb-2">Delete Admin Account</h3>
                  <p className="text-gray-300 mb-4">
                    Permanently remove your admin account and all organizational data. This includes:
                  </p>
                  
                  <div className="bg-gradient-to-r from-slate-900 to-slate-950 rounded-lg p-4 mb-6 border border-slate-600/20">
                    <ul className="space-y-2 text-gray-300">
                      <li className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-red-400 rounded-full"></div>
                        <span>All employee accounts and their data</span>
                      </li>
                      <li className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-red-400 rounded-full"></div>
                        <span>Training progress and simulation history</span>
                      </li>
                      <li className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-red-400 rounded-full"></div>
                        <span>Risk assessment data and reports</span>
                      </li>
                      <li className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-red-400 rounded-full"></div>
                        <span>Organizational settings and configurations</span>
                      </li>
                      <li className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-red-400 rounded-full"></div>
                        <span>Your admin account and all permissions</span>
                      </li>
                    </ul>
                  </div>
                </div>

                {/* Disclaimer */}
                <div className="bg-yellow-900/20 border border-yellow-800/50 rounded-lg p-4">
                  <div className="flex items-start space-x-3">
                    <ExclamationTriangleIcon className="w-5 h-5 text-yellow-400 flex-shrink-0 mt-0.5" />
                    <div>
                      <h4 className="text-sm font-semibold text-yellow-300 mb-1">
                        Important Notice
                      </h4>
                      <p className="text-sm text-yellow-200/80">
                        Once deleted, this data cannot be recovered. If you need to continue using the 
                        CTRP platform, you will need to create a new admin account and rebuild your 
                        organization from scratch.
                      </p>
                    </div>
                  </div>
                </div>

                {/* Delete Button */}
                <div className="pt-4 border-t border-gray-600">
                  <button
                    onClick={handleDeleteAccount}
                    className="inline-flex items-center px-6 py-3 bg-red-600 border border-transparent rounded-md text-sm font-medium text-white hover:bg-red-700 focus:ring-2 focus:ring-red-500 focus:ring-offset-2 focus:ring-offset-gray-800 transition-colors"
                  >
                    <ExclamationTriangleIcon className="w-4 h-4 mr-2" />
                    Delete My Account Forever
                  </button>
                </div>
              </div>
            </div>
          </div>
        );
      
      default:
        return null;
    }
  };

  return (
    <AdminLayout>
      <div className="max-w-7xl mx-auto">
        {/* Page Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">Admin Settings</h1>
          <p className="text-gray-400">
            Manage system configuration, user accounts, and administrative functions
          </p>
        </div>

        {/* Settings Navigation Tabs */}
        <div className="mb-8">
          <div className="border-b border-gray-700">
            <nav className="-mb-px flex space-x-8">
              {tabs.map((tab) => {
                const Icon = tab.icon;
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`group inline-flex items-center py-4 px-1 border-b-2 font-medium text-sm ${
                      activeTab === tab.id
                        ? 'border-blue-500 text-blue-400'
                        : 'border-transparent text-gray-400 hover:text-gray-300 hover:border-gray-300'
                    }`}
                  >
                    <Icon
                      className={`mr-2 h-5 w-5 ${
                        activeTab === tab.id
                          ? 'text-blue-400'
                          : 'text-gray-400 group-hover:text-gray-300'
                      }`}
                    />
                    {tab.name}
                  </button>
                );
              })}
            </nav>
          </div>
        </div>

        {/* Tab Content */}
        <div className="min-h-[500px]">
          {renderTabContent()}
        </div>

        {/* Admin Account Delete Modal */}
        <AdminAccountDeleteModal
          isOpen={showDeleteModal}
          onClose={cancelDeleteAccount}
          onConfirm={confirmDeleteAccount}
          isDeleting={isDeletingAccount}
        />
      </div>
    </AdminLayout>
  );
}

export default AdminSettings;