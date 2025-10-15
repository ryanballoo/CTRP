// Frontend/src/components/admin/modals/ConfirmDeleteModal.jsx
import React from 'react';
import Modal from '../../common/Modal';
import { 
  ExclamationTriangleIcon,
  UserIcon,
  UsersIcon
} from '@heroicons/react/24/outline';

const ConfirmDeleteModal = ({ 
  isOpen, 
  onClose, 
  onConfirm, 
  employeeCount = 1,
  employeeNames = [],
  isDeleting = false 
}) => {
  const isSingleEmployee = employeeCount === 1;
  const isMultipleEmployees = employeeCount > 1;
  const isBulkDelete = employeeCount > 10; // Consider bulk if more than 10

  // Generate appropriate title and message based on deletion type
  const getModalContent = () => {
    if (isSingleEmployee) {
      return {
        title: 'Delete Employee Account',
        icon: UserIcon,
        message: `Are you sure you want to delete ${employeeNames[0] || 'this employee'}? This action cannot be undone.`,
        confirmText: 'Delete Employee'
      };
    } else if (isBulkDelete) {
      return {
        title: 'Delete All Employees',
        icon: UsersIcon,
        message: `Are you sure you want to delete all ${employeeCount} employees? This will permanently remove all employee accounts and their data. This action cannot be undone.`,
        confirmText: `Delete All ${employeeCount} Employees`
      };
    } else {
      return {
        title: 'Delete Multiple Employees',
        icon: UsersIcon,
        message: `Are you sure you want to delete ${employeeCount} selected employees? This action cannot be undone.`,
        confirmText: `Delete ${employeeCount} Employees`
      };
    }
  };

  const { title, icon: IconComponent, message, confirmText } = getModalContent();

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={title}
      size="md"
    >
      <div className="space-y-6">
        {/* Warning Icon and Message */}
        <div className="flex items-start space-x-4">
          <div className="flex-shrink-0">
            <ExclamationTriangleIcon className="w-8 h-8 text-red-400" />
          </div>
          <div className="flex-1">
            <p className="text-gray-300 text-sm leading-relaxed">
              {message}
            </p>
          </div>
        </div>

        {/* Employee List Preview (for small selections) */}
        {isMultipleEmployees && !isBulkDelete && employeeNames.length > 0 && (
          <div className="bg-[#1a1a1a] rounded-lg p-4 border border-gray-700">
            <div className="flex items-center space-x-2 mb-3">
              <IconComponent className="w-4 h-4 text-gray-400" />
              <span className="text-sm font-medium text-gray-300">
                Employees to be deleted:
              </span>
            </div>
            <div className="space-y-1 max-h-32 overflow-y-auto">
              {employeeNames.slice(0, 10).map((name, index) => (
                <div key={index} className="text-sm text-gray-400 pl-2">
                  • {name}
                </div>
              ))}
              {employeeNames.length > 10 && (
                <div className="text-sm text-gray-500 pl-2 italic">
                  ... and {employeeNames.length - 10} more
                </div>
              )}
            </div>
          </div>
        )}

        {/* Warning Notice */}
        <div className="bg-red-900/20 border border-red-800/30 rounded-lg p-4">
          <div className="flex items-start space-x-3">
            <ExclamationTriangleIcon className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
            <div>
              <h4 className="text-sm font-medium text-red-300 mb-1">
                Permanent Action
              </h4>
              <p className="text-sm text-red-200/80">
                This action will permanently delete the selected employee account{employeeCount > 1 ? 's' : ''} 
                and all associated data. This cannot be undone.
              </p>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center justify-end space-x-3 pt-4 border-t border-gray-700">
          <button
            onClick={onClose}
            disabled={isDeleting}
            className="px-4 py-2 text-sm font-medium text-gray-300 bg-transparent border border-gray-600 rounded-md hover:bg-gray-700 hover:border-gray-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Cancel
          </button>
          <button
            onClick={onConfirm}
            disabled={isDeleting}
            className="px-4 py-2 text-sm font-medium text-white bg-red-600 border border-transparent rounded-md hover:bg-red-700 focus:ring-2 focus:ring-red-500 focus:ring-offset-2 focus:ring-offset-gray-800 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isDeleting ? (
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                <span>Deleting...</span>
              </div>
            ) : (
              confirmText
            )}
          </button>
        </div>
      </div>
    </Modal>
  );
};

export default ConfirmDeleteModal;