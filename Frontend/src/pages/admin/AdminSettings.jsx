import React, { useState } from "react";
import AdminLayout from "../../components/layout/AdminLayout";
import CsvEmployeeUploadCard from "../../components/admin/cards/CsvEmployeeUploadCard";
import EmployeeManagement from "../../components/admin/EmployeeManagement";
import { 
  UsersIcon,
  CogIcon,
  DocumentTextIcon,
  ShieldCheckIcon 
} from '@heroicons/react/24/outline';

function AdminSettings() {
  const [activeTab, setActiveTab] = useState('employee-management');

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
              
              <div className="mt-8 p-6 bg-[#2a2a2a] rounded-lg">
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
                  <div className="mt-3 p-4 bg-[#1a1a1a] rounded border font-mono text-sm">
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
            <div className="p-6 bg-[#1a1a1a] rounded-lg">
              <h3 className="text-xl font-semibold text-white mb-4">System Configuration</h3>
              <p className="text-gray-400">System configuration options coming soon...</p>
            </div>
          </div>
        );
      
      case 'security':
        return (
          <div className="space-y-6">
            <div className="p-6 bg-[#1a1a1a] rounded-lg">
              <h3 className="text-xl font-semibold text-white mb-4">Security Settings</h3>
              <p className="text-gray-400">Security configuration options coming soon...</p>
            </div>
          </div>
        );
      
      case 'reports':
        return (
          <div className="space-y-6">
            <div className="p-6 bg-[#1a1a1a] rounded-lg">
              <h3 className="text-xl font-semibold text-white mb-4">Reports & Logs</h3>
              <p className="text-gray-400">Reporting and logging features coming soon...</p>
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
      </div>
    </AdminLayout>
  );
}

export default AdminSettings;