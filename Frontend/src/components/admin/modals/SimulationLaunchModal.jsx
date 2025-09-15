import React, { useState } from 'react';
import Modal from '../../common/Modal';
import { 
  EnvelopeIcon, 
  DevicePhoneMobileIcon, 
  PhoneIcon
} from '@heroicons/react/24/outline';

const SimulationLaunchModal = ({ isOpen, onClose, onLaunch }) => {
  const [formData, setFormData] = useState({
    simulationType: 'phishing',
    targetType: 'department',
    targetGroup: 'All Departments',
    scheduleType: 'immediate',
    scheduleDate: '',
    scheduleTime: '',
    description: ''
  });

  const [isLoading, setIsLoading] = useState(false);

  const simulationTypes = [
    {
      id: 'phishing',
      name: 'Phishing Email',
      description: 'Simulate malicious email attacks',
      icon: EnvelopeIcon,
      color: 'text-blue-400'
    },
    {
      id: 'smishing',
      name: 'SMS Phishing',
      description: 'Simulate malicious SMS messages',
      icon: DevicePhoneMobileIcon,
      color: 'text-green-400'
    },
    {
      id: 'vishing',
      name: 'Voice Phishing',
      description: 'Simulate malicious phone calls',
      icon: PhoneIcon,
      color: 'text-purple-400'
    }
  ];

  const departments = [
    'All Departments',
    'Human Resources',
    'Finance',
    'Engineering',
    'Sales',
    'Marketing',
    'Operations',
    'Information Technology',
    'Legal',
    'Executive'
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      onLaunch(formData);
      onClose();
      
      // Reset form
      setFormData({
        simulationType: 'phishing',
        targetType: 'department',
        targetGroup: 'All Departments',
        scheduleType: 'immediate',
        scheduleDate: '',
        scheduleTime: '',
        description: ''
      });
    } catch (error) {
      console.error('Failed to launch simulation:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="Launch New Simulation"
      size="lg"
    >
      <form onSubmit={handleSubmit} className="space-y-6">
        
        {/* Simulation Type Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-4">
            Simulation Type
          </label>
          <div className="grid grid-cols-1 gap-3">
            {simulationTypes.map(type => (
              <div
                key={type.id}
                className={`
                  relative cursor-pointer rounded-lg p-4 border-2 transition-all
                  ${formData.simulationType === type.id 
                    ? 'border-blue-500 bg-blue-500 bg-opacity-10' 
                    : 'border-gray-600 hover:border-gray-500'
                  }
                `}
                onClick={() => handleInputChange('simulationType', type.id)}
              >
                <div className="flex items-center space-x-3">
                  <type.icon className={`w-6 h-6 ${type.color}`} />
                  <div className="flex-1">
                    <h4 className="text-white font-medium">{type.name}</h4>
                    <p className="text-gray-400 text-sm">{type.description}</p>
                  </div>
                  <div className={`
                    w-4 h-4 rounded-full border-2 
                    ${formData.simulationType === type.id 
                      ? 'border-blue-500 bg-blue-500' 
                      : 'border-gray-400'
                    }
                  `} />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Target Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-3">
            Target Group
          </label>
          <select
            value={formData.targetGroup}
            onChange={(e) => handleInputChange('targetGroup', e.target.value)}
            className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            required
          >
            {departments.map(dept => (
              <option 
                key={dept} 
                value={dept}
                className={dept === 'All Departments' ? 'font-semibold bg-blue-600' : ''}
              >
                {dept === 'All Departments' ? '🌐 ' + dept : dept}
              </option>
            ))}
          </select>
          {formData.targetGroup === 'All Departments' && (
            <p className="mt-2 text-sm text-blue-400">
              ℹ️ This simulation will target all departments across the organization
            </p>
          )}
        </div>

        {/* Schedule Type */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-3">
            Schedule
          </label>
          <div className="space-y-3">
            <label className="flex items-center space-x-3 cursor-pointer">
              <input
                type="radio"
                name="scheduleType"
                value="immediate"
                checked={formData.scheduleType === 'immediate'}
                onChange={(e) => handleInputChange('scheduleType', e.target.value)}
                className="text-blue-500"
              />
              <span className="text-white">Launch Immediately</span>
            </label>
            <label className="flex items-center space-x-3 cursor-pointer">
              <input
                type="radio"
                name="scheduleType"
                value="scheduled"
                checked={formData.scheduleType === 'scheduled'}
                onChange={(e) => handleInputChange('scheduleType', e.target.value)}
                className="text-blue-500"
              />
              <span className="text-white">Schedule for Later</span>
            </label>
          </div>

          {/* Schedule Date/Time */}
          {formData.scheduleType === 'scheduled' && (
            <div className="mt-4 grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs text-gray-400 mb-1">Date</label>
                <input
                  type="date"
                  value={formData.scheduleDate}
                  onChange={(e) => handleInputChange('scheduleDate', e.target.value)}
                  className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                  required
                />
              </div>
              <div>
                <label className="block text-xs text-gray-400 mb-1">Time</label>
                <input
                  type="time"
                  value={formData.scheduleTime}
                  onChange={(e) => handleInputChange('scheduleTime', e.target.value)}
                  className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                  required
                />
              </div>
            </div>
          )}
        </div>

        {/* Description */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-3">
            Description (Optional)
          </label>
          <textarea
            value={formData.description}
            onChange={(e) => handleInputChange('description', e.target.value)}
            placeholder="Add any additional notes or context for this simulation..."
            rows={3}
            className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Action Buttons */}
        <div className="flex justify-end space-x-4 pt-4 border-t border-gray-700">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-2 text-gray-400 hover:text-white transition-colors"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={isLoading}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? (
              <div className="flex items-center space-x-2">
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                <span>Launching...</span>
              </div>
            ) : (
              'Launch Simulation'
            )}
          </button>
        </div>

      </form>
    </Modal>
  );
};

export default SimulationLaunchModal;