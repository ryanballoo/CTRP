import React, { useState, useEffect } from 'react';
import phishingService from '../../../services/phishingService';

const SimulationEditModal = ({ isOpen, onClose, simulation, onEditComplete }) => {
  const [loading, setLoading] = useState(false);
  
  const [formData, setFormData] = useState({
    subject: '',
    body: '',
    note: ''
  });
  
  const [errors, setErrors] = useState({});
  const [hasChanges, setHasChanges] = useState(false);

  // Initialize form data when simulation changes
  useEffect(() => {
    if (simulation) {
      setFormData({
        subject: simulation.subject || '',
        body: simulation.body || '',
        note: ''
      });
      setHasChanges(false);
    }
  }, [simulation]);

  // Handle input changes
  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    
    // Check if there are changes
    if (simulation) {
      const hasSubjectChange = name === 'subject' ? value !== simulation.subject : formData.subject !== simulation.subject;
      const hasBodyChange = name === 'body' ? value !== simulation.body : formData.body !== simulation.body;
      const hasNoteChange = formData.note.trim() !== '';
      
      setHasChanges(hasSubjectChange || hasBodyChange || hasNoteChange);
    }
    
    // Clear specific error if field is being corrected
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  // Validate form data
  const validateForm = () => {
    const newErrors = {};
    
    if (!formData.subject.trim()) {
      newErrors.subject = 'Subject is required';
    } else if (formData.subject.length > 200) {
      newErrors.subject = 'Subject must be less than 200 characters';
    }
    
    if (!formData.body.trim()) {
      newErrors.body = 'Email body is required';
    } else if (formData.body.length > 10000) {
      newErrors.body = 'Email body must be less than 10,000 characters';
    }
    
    if (formData.note && formData.note.length > 500) {
      newErrors.note = 'Note must be less than 500 characters';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }
    
    if (!hasChanges) {
      onClose();
      return;
    }

    setLoading(true);
    try {
      const result = await phishingService.editSimulation(simulation._id, formData);
      
      // Reset form and close modal
      setFormData({
        subject: '',
        body: '',
        note: ''
      });
      setHasChanges(false);
      
      // Call the completion callback with the result
      if (onEditComplete) {
        onEditComplete(result);
      }
      
      if (result.success) {
        onClose();
      }
    } catch (error) {
      console.error('Failed to edit simulation:', error);
      if (onEditComplete) {
        onEditComplete({
          success: false,
          message: 'Failed to edit simulation',
          error: error.message
        });
      }
    } finally {
      setLoading(false);
    }
  };

  // Handle cancel
  const handleCancel = () => {
    if (hasChanges) {
      const confirmed = window.confirm('You have unsaved changes. Are you sure you want to cancel?');
      if (!confirmed) {
        return;
      }
    }
    
    // Reset form and close
    if (simulation) {
      setFormData({
        subject: simulation.subject || '',
        body: simulation.body || '',
        note: ''
      });
    }
    setErrors({});
    setHasChanges(false);
    onClose();
  };

  if (!isOpen || !simulation) {
    return null;
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg w-full max-w-4xl max-h-[90vh] overflow-hidden flex flex-col">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
          <h2 className="text-xl font-semibold text-gray-900">
            Edit Simulation
          </h2>
          <button
            onClick={handleCancel}
            className="text-gray-400 hover:text-gray-600 transition-colors"
            aria-label="Close modal"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="flex-1 overflow-hidden flex flex-col">
          <div className="flex-1 px-6 py-4 overflow-y-auto">
            {/* Simulation Info */}
            <div className="mb-6 p-4 bg-gray-50 rounded-lg">
              <h3 className="text-sm font-medium text-gray-700 mb-2">Simulation Details</h3>
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="font-medium">ID:</span> {simulation._id}
                </div>
                <div>
                  <span className="font-medium">Organization:</span> {simulation.organization_id}
                </div>
                <div>
                  <span className="font-medium">Created:</span> {
                    new Date(simulation.created_at).toLocaleString()
                  }
                </div>
                <div>
                  <span className="font-medium">Status:</span> {simulation.status}
                </div>
              </div>
            </div>

            {/* Subject Field */}
            <div className="mb-6">
              <label htmlFor="subject" className="block text-sm font-medium text-gray-700 mb-2">
                Email Subject *
              </label>
              <input
                type="text"
                id="subject"
                name="subject"
                value={formData.subject}
                onChange={handleInputChange}
                className={`w-full px-3 py-2 border rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 ${
                  errors.subject ? 'border-red-300' : 'border-gray-300'
                }`}
                placeholder="Enter email subject..."
                maxLength={200}
              />
              {errors.subject && (
                <p className="mt-1 text-sm text-red-600">{errors.subject}</p>
              )}
              <p className="mt-1 text-xs text-gray-500">
                {formData.subject.length}/200 characters
              </p>
            </div>

            {/* Body Field */}
            <div className="mb-6">
              <label htmlFor="body" className="block text-sm font-medium text-gray-700 mb-2">
                Email Body *
              </label>
              <textarea
                id="body"
                name="body"
                value={formData.body}
                onChange={handleInputChange}
                rows={12}
                className={`w-full px-3 py-2 border rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-vertical ${
                  errors.body ? 'border-red-300' : 'border-gray-300'
                }`}
                placeholder="Enter email body content..."
                maxLength={10000}
              />
              {errors.body && (
                <p className="mt-1 text-sm text-red-600">{errors.body}</p>
              )}
              <p className="mt-1 text-xs text-gray-500">
                {formData.body.length}/10,000 characters
              </p>
            </div>

            {/* Note Field */}
            <div className="mb-6">
              <label htmlFor="note" className="block text-sm font-medium text-gray-700 mb-2">
                Edit Note (Optional)
              </label>
              <textarea
                id="note"
                name="note"
                value={formData.note}
                onChange={handleInputChange}
                rows={3}
                className={`w-full px-3 py-2 border rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-vertical ${
                  errors.note ? 'border-red-300' : 'border-gray-300'
                }`}
                placeholder="Add a note about this edit (optional)..."
                maxLength={500}
              />
              {errors.note && (
                <p className="mt-1 text-sm text-red-600">{errors.note}</p>
              )}
              <p className="mt-1 text-xs text-gray-500">
                {formData.note.length}/500 characters
              </p>
            </div>

            {/* Warning */}
            <div className="mb-4 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
              <div className="flex items-start">
                <svg className="w-5 h-5 text-yellow-400 mt-0.5 mr-3 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                </svg>
                <div>
                  <p className="text-sm text-yellow-800">
                    <strong>Warning:</strong> This edit bypasses the content sanitizer. Ensure the content is appropriate for training purposes and follows security guidelines.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Footer */}
          <div className="px-6 py-4 border-t border-gray-200 flex items-center justify-between">
            <div className="flex items-center text-sm text-gray-500">
              {hasChanges && (
                <span className="text-orange-600 font-medium">• Unsaved changes</span>
              )}
            </div>
            <div className="flex space-x-3">
              <button
                type="button"
                onClick={handleCancel}
                className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition-colors"
                disabled={loading}
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading || !hasChanges}
                className="px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
              >
                {loading ? 'Saving...' : 'Save Changes'}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};

export default SimulationEditModal;