import React, { useState, useEffect } from 'react';
import Modal from '../../common/Modal';
import { 
  EnvelopeIcon, 
  CheckIcon,
  UserGroupIcon,
  UserIcon,
  FunnelIcon
} from '@heroicons/react/24/outline';
import axios from 'axios';

const SimulationLaunchModal = ({ isOpen, onClose, onLaunch }) => {
  const [formData, setFormData] = useState({
    simulationType: 'phishing',
    targetType: 'department',
    selectedDepartment: '',
    selectedUsers: [],
    scheduleType: 'immediate',
    scheduleDate: '',
    scheduleTime: '',
    description: ''
  });

  const [isLoading, setIsLoading] = useState(false);
  const [departments, setDepartments] = useState([]);
  const [departmentUsers, setDepartmentUsers] = useState([]);
  const [loadingUsers, setLoadingUsers] = useState(false);
  const [riskFilter, setRiskFilter] = useState('all');
  const [selectAll, setSelectAll] = useState(false);

  // Load departments when modal opens
  useEffect(() => {
    if (isOpen) {
      loadDepartments();
    }
  }, [isOpen]);

  const loadDepartments = async () => {
    try {
      const token = localStorage.getItem('token');
      console.log('Loading departments with token:', token ? 'Token exists' : 'No token');
      
      const response = await axios.get('/api/users/departments/', {
        headers: { Authorization: `Bearer ${token}` }
      });
      
      console.log('Departments API response:', response.data);
      
      const departmentsList = response.data.departments || [];
      console.log('Setting departments:', departmentsList);
      
      // Add "All Departments" option
      const allDepartmentsOption = { id: 'all', name: 'All Departments' };
      setDepartments([allDepartmentsOption, ...departmentsList]);
    } catch (error) {
      console.error('Failed to load departments:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      setDepartments([]);
    }
  };

  const loadDepartmentUsers = async (departmentName) => {
    if (!departmentName) return;
    
    setLoadingUsers(true);
    try {
      const token = localStorage.getItem('token');
      
      if (departmentName === 'All Departments') {
        // Load all users from all departments
        const response = await axios.get('/api/users/employees/', {
          headers: { Authorization: `Bearer ${token}` }
        });
        
        const allUsers = response.data.data?.employees || response.data.employees || [];
        // Transform to match expected format
        const transformedUsers = allUsers.map(user => ({
          user_id: user.userID,
          email: user.email,
          first_name: user.firstName || '',
          last_name: user.lastName || '',
          full_name: `${user.firstName || ''} ${user.lastName || ''}`.trim(),
          department: user.department || 'Unknown',
          risk_level: (user.risk_score >= 70) ? 'HIGH' : (user.risk_score >= 40) ? 'MEDIUM' : 'LOW',
          risk_score: user.risk_score || 0
        }));
        
        setDepartmentUsers(transformedUsers);
      } else {
        // Load users from specific department
        const response = await axios.get(`/api/users/departments/${encodeURIComponent(departmentName)}/users/`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        setDepartmentUsers(response.data.users || []);
      }
    } catch (error) {
      console.error('Failed to load department users:', error);
      setDepartmentUsers([]);
    } finally {
      setLoadingUsers(false);
    }
  };

  const handleDepartmentChange = (departmentName) => {
    setFormData(prev => ({ 
      ...prev, 
      selectedDepartment: departmentName,
      selectedUsers: [] // Reset selected users when department changes
    }));
    setSelectAll(false);
    if (departmentName) {
      loadDepartmentUsers(departmentName);
    } else {
      setDepartmentUsers([]);
    }
  };

  const handleUserSelection = (userId, selected) => {
    setFormData(prev => ({
      ...prev,
      selectedUsers: selected 
        ? [...prev.selectedUsers, userId]
        : prev.selectedUsers.filter(id => id !== userId)
    }));
  };

  const handleSelectAll = (selectAll) => {
    setSelectAll(selectAll);
    const filteredUsers = getFilteredUsers();
    setFormData(prev => ({
      ...prev,
      selectedUsers: selectAll ? filteredUsers.map(user => user.user_id) : []
    }));
  };

  const getFilteredUsers = () => {
    if (riskFilter === 'all') return departmentUsers;
    return departmentUsers.filter(user => user.risk_level.toLowerCase() === riskFilter.toLowerCase());
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validation
    if (formData.targetType === 'department' && !formData.selectedDepartment) {
      alert('Please select a department');
      return;
    }
    
    if (formData.targetType === 'users' && formData.selectedUsers.length === 0) {
      alert('Please select at least one user');
      return;
    }
    
    setIsLoading(true);

    try {
      const launchData = {
        ...formData,
        target_users: formData.selectedUsers,
        target_departments: formData.selectedDepartment ? [formData.selectedDepartment] : [],
        selectedUsersData: departmentUsers.filter(user => formData.selectedUsers.includes(user.user_id))
      };
      
      onLaunch(launchData);
      onClose();
      
      // Reset form
      setFormData({
        simulationType: 'phishing',
        targetType: 'department',
        selectedDepartment: '',
        selectedUsers: [],
        scheduleType: 'immediate',
        scheduleDate: '',
        scheduleTime: '',
        description: ''
      });
      setDepartmentUsers([]);
      setSelectAll(false);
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
        
        {/* Simulation Context - Auto-detected */}
        <div className="bg-blue-900/30 border border-blue-600/50 rounded-lg p-4">
          <div className="flex items-center space-x-3">
            <EnvelopeIcon className="w-5 h-5 text-blue-400" />
            <div>
              <h4 className="text-white font-medium">Phishing Email Simulation</h4>
              <p className="text-blue-300 text-sm">Launching campaign from approved phishing email template</p>
            </div>
          </div>
        </div>

        {/* Target Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-3">
            Target Selection
          </label>
          
          {/* Department Selection */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-400 mb-2">
              <UserGroupIcon className="w-4 h-4 inline mr-1" />
              Department
            </label>
            <select
              value={formData.selectedDepartment}
              onChange={(e) => handleDepartmentChange(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              required
            >
              <option value="">Select a department...</option>
              {departments.map(dept => (
                <option key={dept.id} value={dept.name}>
                  {dept.name}
                </option>
              ))}
            </select>
          </div>

          {/* User Selection */}
          {formData.selectedDepartment && (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <label className="text-sm font-medium text-gray-400">
                  <UserIcon className="w-4 h-4 inline mr-1" />
                  {formData.selectedDepartment === 'All Departments' 
                    ? 'Select Target Users (All Departments)' 
                    : 'Select Target Users'
                  }
                </label>
                <div className="flex items-center space-x-2">
                  <FunnelIcon className="w-4 h-4 text-gray-400" />
                  <select
                    value={riskFilter}
                    onChange={(e) => setRiskFilter(e.target.value)}
                    className="bg-gray-700 border border-gray-600 rounded px-2 py-1 text-xs text-white"
                  >
                    <option value="all">All Risk Levels</option>
                    <option value="high">High Risk</option>
                    <option value="medium">Medium Risk</option>
                    <option value="low">Low Risk</option>
                  </select>
                </div>
              </div>

              {loadingUsers ? (
                <div className="text-center py-4 text-gray-400">
                  Loading users...
                </div>
              ) : (
                <div className="space-y-2">
                  {/* Select All Option */}
                  <label className="flex items-center space-x-3 p-2 bg-gray-800 rounded border border-gray-700 cursor-pointer hover:bg-gray-750">
                    <input
                      type="checkbox"
                      checked={selectAll}
                      onChange={(e) => handleSelectAll(e.target.checked)}
                      className="text-blue-500"
                    />
                    <span className="text-white font-medium">
                      Select All ({getFilteredUsers().length} users)
                    </span>
                  </label>

                  {/* User List */}
                  <div className="max-h-48 overflow-y-auto space-y-1">
                    {getFilteredUsers().map(user => (
                      <label
                        key={user.user_id}
                        className="flex items-center justify-between p-2 bg-gray-700 rounded border border-gray-600 cursor-pointer hover:bg-gray-650"
                      >
                        <div className="flex items-center space-x-3">
                          <input
                            type="checkbox"
                            checked={formData.selectedUsers.includes(user.user_id)}
                            onChange={(e) => handleUserSelection(user.user_id, e.target.checked)}
                            className="text-blue-500"
                          />
                          <div>
                            <div className="text-white text-sm">{user.full_name}</div>
                            <div className="text-gray-400 text-xs">{user.email}</div>
                            {formData.selectedDepartment === 'All Departments' && (
                              <div className="text-blue-400 text-xs">{user.department}</div>
                            )}
                          </div>
                        </div>
                        <div className="flex items-center space-x-2">
                          <span className={`px-2 py-1 rounded text-xs font-medium ${
                            user.risk_level === 'HIGH' ? 'bg-red-600 text-white' :
                            user.risk_level === 'MEDIUM' ? 'bg-yellow-600 text-white' :
                            'bg-green-600 text-white'
                          }`}>
                            {user.risk_level}
                          </span>
                          <span className="text-gray-400 text-xs">
                            {Math.round(user.risk_score)}%
                          </span>
                        </div>
                      </label>
                    ))}
                  </div>

                  {getFilteredUsers().length === 0 && (
                    <div className="text-center py-4 text-gray-400">
                      No users found in this department with selected risk filter
                    </div>
                  )}
                </div>
              )}

              {/* Selected Count */}
              {formData.selectedUsers.length > 0 && (
                <div className="mt-2 p-2 bg-blue-900/50 border border-blue-700 rounded">
                  <p className="text-blue-300 text-sm">
                    <CheckIcon className="w-4 h-4 inline mr-1" />
                    {formData.selectedUsers.length} user{formData.selectedUsers.length !== 1 ? 's' : ''} selected for simulation
                  </p>
                </div>
              )}
            </div>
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