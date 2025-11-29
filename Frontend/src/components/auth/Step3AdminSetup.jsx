import React, { useState } from "react";

function Step3AdminSetup({ formData, setFormData }) {
  const [passwordError, setPasswordError] = useState('');

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));

    // Password validation
    if (field === 'confirmPassword' || field === 'password') {
      const password = field === 'password' ? value : formData.password;
      const confirmPassword = field === 'confirmPassword' ? value : formData.confirmPassword;
      
      if (confirmPassword && password !== confirmPassword) {
        setPasswordError('Passwords do not match');
      } else {
        setPasswordError('');
      }
    }
  };

  return (
    <div className="space-y-6">
      <h3 className="text-white text-xl font-medium mb-6">Admin Account Setup</h3>
      
      {/* Admin First Name */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          First Name *
        </label>
        <input
          type="text"
          value={formData.adminFirstName || ''}
          onChange={(e) => handleInputChange('adminFirstName', e.target.value)}
          placeholder="Enter first name"
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        />
      </div>

      {/* Admin Last Name */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          Last Name *
        </label>
        <input
          type="text"
          value={formData.adminLastName || ''}
          onChange={(e) => handleInputChange('adminLastName', e.target.value)}
          placeholder="Enter last name"
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        />
      </div>

      {/* Admin Email */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          Admin Email *
        </label>
        <input
          type="email"
          value={formData.adminEmail || ''}
          onChange={(e) => handleInputChange('adminEmail', e.target.value)}
          placeholder="Enter admin email address"
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        />
      </div>

      {/* Username */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          Username *
        </label>
        <input
          type="text"
          value={formData.username || ''}
          onChange={(e) => handleInputChange('username', e.target.value)}
          placeholder="Enter username"
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        />
      </div>

      {/* Password */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          Password *
        </label>
        <input
          type="password"
          value={formData.password || ''}
          onChange={(e) => handleInputChange('password', e.target.value)}
          placeholder="Enter password"
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        />
        <p className="text-gray-400 text-xs mt-1">
          Password should be at least 8 characters long
        </p>
      </div>

      {/* Confirm Password */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          Confirm Password *
        </label>
        <input
          type="password"
          value={formData.confirmPassword || ''}
          onChange={(e) => handleInputChange('confirmPassword', e.target.value)}
          placeholder="Confirm your password"
          className={`w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border focus:outline-none focus:ring-2 focus:border-transparent ${
            passwordError 
              ? 'border-red-500 focus:ring-red-500' 
              : 'border-[#3a3a3a] focus:ring-blue-500'
          }`}
          required
        />
        {passwordError && (
          <p className="text-red-400 text-xs mt-1">{passwordError}</p>
        )}
      </div>
    </div>
  );
}

export default Step3AdminSetup;
