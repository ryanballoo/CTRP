// Frontend/src/components/admin/modals/AdminAccountDeleteModal.jsx
import React, { useState } from 'react';
import Modal from '../../common/Modal';
import { 
  ExclamationTriangleIcon,
  ShieldExclamationIcon
} from '@heroicons/react/24/outline';

const AdminAccountDeleteModal = ({ 
  isOpen, 
  onClose, 
  onConfirm, 
  isDeleting = false 
}) => {
  const [confirmationText, setConfirmationText] = useState('');
  const requiredText = 'DELETE_MY_ACCOUNT'; // Must match backend requirement
  const isConfirmationValid = confirmationText === requiredText;

  const handleTextChange = (e) => {
    setConfirmationText(e.target.value);
  };

  const handleConfirm = () => {
    if (isConfirmationValid) {
      onConfirm(confirmationText); // Pass confirmation text to parent
    }
  };

  const handleClose = () => {
    setConfirmationText(''); // Reset text when closing
    onClose();
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={handleClose}
      title="Delete Admin Account"
      size="md"
    >
      <div className="space-y-6">
        {/* Critical Warning Header */}
        <div className="flex items-start space-x-4">
          <div className="flex-shrink-0">
            <ShieldExclamationIcon className="w-8 h-8 text-red-500" />
          </div>
          <div className="flex-1">
            <h3 className="text-lg font-semibold text-red-400 mb-2">
              Critical Operation
            </h3>
            <p className="text-gray-300 text-sm leading-relaxed">
              <strong>Deleting your account will permanently remove all employee accounts 
              and organizational data associated with your company.</strong>
            </p>
          </div>
        </div>

        {/* Detailed Warning */}
        <div className="bg-red-900/30 border border-red-800/50 rounded-lg p-5">
          <div className="space-y-3">
            <div className="flex items-center space-x-2">
              <ExclamationTriangleIcon className="w-5 h-5 text-red-400" />
              <h4 className="text-sm font-bold text-red-300">
                This action is irreversible
              </h4>
            </div>
            
            <div className="text-sm text-red-200/90 space-y-2 pl-7">
              <p>• All employee accounts will be permanently deleted</p>
              <p>• All organizational training data will be lost</p>
              <p>• All risk assessment records will be removed</p>
              <p>• All simulation history will be erased</p>
              <p>• Your admin account and permissions will be revoked</p>
            </div>
          </div>
        </div>

        {/* Confirmation Input */}
        <div className="space-y-3">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              To confirm deletion, type <span className="font-bold text-red-400">"{requiredText}"</span> in the field below:
            </label>
            <input
              type="text"
              value={confirmationText}
              onChange={handleTextChange}
              placeholder={`Type "${requiredText}" to confirm`}
              disabled={isDeleting}
              className="w-full px-3 py-2 bg-[#1a1a1a] border border-gray-600 rounded-md text-white placeholder-gray-500 focus:ring-2 focus:ring-red-500 focus:border-red-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            />
          </div>
          
          {/* Validation Message */}
          {confirmationText && !isConfirmationValid && (
            <p className="text-sm text-red-400 flex items-center space-x-2">
              <ExclamationTriangleIcon className="w-4 h-4" />
              <span>Text does not match. Please type "{requiredText}" exactly.</span>
            </p>
          )}
          
          {isConfirmationValid && (
            <p className="text-sm text-green-400 flex items-center space-x-2">
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
              </svg>
              <span>Confirmation text matches. You may proceed.</span>
            </p>
          )}
        </div>

        {/* Final Warning */}
        <div className="bg-gray-800/50 border border-gray-600 rounded-lg p-4">
          <p className="text-xs text-gray-400 leading-relaxed">
            <strong>Note:</strong> After deletion, you will be automatically logged out and redirected. 
            If you need to recreate an admin account, you will need to go through the full signup process again 
            with a new organization setup.
          </p>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center justify-end space-x-3 pt-4 border-t border-gray-700">
          <button
            onClick={handleClose}
            disabled={isDeleting}
            className="px-4 py-2 text-sm font-medium text-gray-300 bg-transparent border border-gray-600 rounded-md hover:bg-gray-700 hover:border-gray-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Cancel
          </button>
          <button
            onClick={handleConfirm}
            disabled={!isConfirmationValid || isDeleting}
            className="px-4 py-2 text-sm font-medium text-white bg-red-600 border border-transparent rounded-md hover:bg-red-700 focus:ring-2 focus:ring-red-500 focus:ring-offset-2 focus:ring-offset-gray-800 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isDeleting ? (
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                <span>Deleting Account...</span>
              </div>
            ) : (
              'Delete My Account Forever'
            )}
          </button>
        </div>
      </div>
    </Modal>
  );
};

export default AdminAccountDeleteModal;