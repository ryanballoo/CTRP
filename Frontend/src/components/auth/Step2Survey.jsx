import React from "react";

function Step2Survey({ formData, setFormData }) {
  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleCheckboxChange = (field, value, checked) => {
    setFormData(prev => {
      const currentValues = prev[field] || [];
      if (checked) {
        return {
          ...prev,
          [field]: [...currentValues, value]
        };
      } else {
        return {
          ...prev,
          [field]: currentValues.filter(item => item !== value)
        };
      }
    });
  };

  return (
    <div className="space-y-6">
      <h3 className="text-white text-xl font-medium mb-6">Security Practices Survey</h3>
      
      {/* MFA Question */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-3">
          Does your company currently use Multi-Factor Authentication (MFA)? *
        </label>
        <div className="space-y-2">
          <label className="flex items-center">
            <input
              type="radio"
              name="mfaUsage"
              value="yes"
              checked={formData.mfaUsage === 'yes'}
              onChange={(e) => handleInputChange('mfaUsage', e.target.value)}
              className="w-4 h-4 text-blue-600 bg-[#2a2a2a] border-[#3a3a3a] focus:ring-blue-500"
            />
            <span className="ml-2 text-gray-300">Yes</span>
          </label>
          <label className="flex items-center">
            <input
              type="radio"
              name="mfaUsage"
              value="no"
              checked={formData.mfaUsage === 'no'}
              onChange={(e) => handleInputChange('mfaUsage', e.target.value)}
              className="w-4 h-4 text-blue-600 bg-[#2a2a2a] border-[#3a3a3a] focus:ring-blue-500"
            />
            <span className="ml-2 text-gray-300">No</span>
          </label>
        </div>
      </div>

      {/* Training Frequency */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          How often are employees trained on cybersecurity? *
        </label>
        <select
          value={formData.trainingFrequency || ''}
          onChange={(e) => handleInputChange('trainingFrequency', e.target.value)}
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        >
          <option value="">Select training frequency</option>
          <option value="never">Never</option>
          <option value="once-year">Once a year</option>
          <option value="quarterly">Quarterly</option>
          <option value="ongoing">Ongoing</option>
        </select>
      </div>

      {/* IT/Security Team */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-3">
          Do you have a dedicated IT/Security team? *
        </label>
        <div className="space-y-2">
          <label className="flex items-center">
            <input
              type="radio"
              name="itTeam"
              value="yes"
              checked={formData.itTeam === 'yes'}
              onChange={(e) => handleInputChange('itTeam', e.target.value)}
              className="w-4 h-4 text-blue-600 bg-[#2a2a2a] border-[#3a3a3a] focus:ring-blue-500"
            />
            <span className="ml-2 text-gray-300">Yes</span>
          </label>
          <label className="flex items-center">
            <input
              type="radio"
              name="itTeam"
              value="no"
              checked={formData.itTeam === 'no'}
              onChange={(e) => handleInputChange('itTeam', e.target.value)}
              className="w-4 h-4 text-blue-600 bg-[#2a2a2a] border-[#3a3a3a] focus:ring-blue-500"
            />
            <span className="ml-2 text-gray-300">No</span>
          </label>
          <label className="flex items-center">
            <input
              type="radio"
              name="itTeam"
              value="outsourced"
              checked={formData.itTeam === 'outsourced'}
              onChange={(e) => handleInputChange('itTeam', e.target.value)}
              className="w-4 h-4 text-blue-600 bg-[#2a2a2a] border-[#3a3a3a] focus:ring-blue-500"
            />
            <span className="ml-2 text-gray-300">Outsourced</span>
          </label>
        </div>
      </div>

      {/* Security Tools */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-3">
          Security tools in use? (Select all that apply)
        </label>
        <div className="space-y-2">
          {['Firewalls', 'Antivirus', 'SIEM', 'Endpoint Security', 'Other'].map((tool) => (
            <label key={tool} className="flex items-center">
              <input
                type="checkbox"
                checked={(formData.securityTools || []).includes(tool)}
                onChange={(e) => handleCheckboxChange('securityTools', tool, e.target.checked)}
                className="w-4 h-4 text-blue-600 bg-[#2a2a2a] border-[#3a3a3a] rounded focus:ring-blue-500"
              />
              <span className="ml-2 text-gray-300">{tool}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Security Incident */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-3">
          Has the company experienced a security incident in the last 12 months? *
        </label>
        <div className="space-y-2">
          <label className="flex items-center">
            <input
              type="radio"
              name="securityIncident"
              value="yes"
              checked={formData.securityIncident === 'yes'}
              onChange={(e) => handleInputChange('securityIncident', e.target.value)}
              className="w-4 h-4 text-blue-600 bg-[#2a2a2a] border-[#3a3a3a] focus:ring-blue-500"
            />
            <span className="ml-2 text-gray-300">Yes</span>
          </label>
          <label className="flex items-center">
            <input
              type="radio"
              name="securityIncident"
              value="no"
              checked={formData.securityIncident === 'no'}
              onChange={(e) => handleInputChange('securityIncident', e.target.value)}
              className="w-4 h-4 text-blue-600 bg-[#2a2a2a] border-[#3a3a3a] focus:ring-blue-500"
            />
            <span className="ml-2 text-gray-300">No</span>
          </label>
        </div>
      </div>
    </div>
  );
}

export default Step2Survey;
