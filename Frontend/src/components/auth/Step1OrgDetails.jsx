import React from "react";

function Step1OrgDetails({ formData, setFormData }) {
  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  return (
    <div className="space-y-6">
      <h3 className="text-white text-xl font-medium mb-6">Organization Details</h3>
      
      {/* Organization Name */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          Organization Name *
        </label>
        <input
          type="text"
          value={formData.organizationName || ''}
          onChange={(e) => handleInputChange('organizationName', e.target.value)}
          placeholder="Enter your organization name"
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        />
      </div>

      {/* Industry Type */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          Industry Type *
        </label>
        <select
          value={formData.industryType || ''}
          onChange={(e) => handleInputChange('industryType', e.target.value)}
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        >
          <option value="">Select an industry</option>
          <option value="Finance">Finance</option>
          <option value="Healthcare">Healthcare</option>
          <option value="Education">Education</option>
          <option value="Technology">Technology</option>
          <option value="Government">Government</option>
          <option value="Other">Other</option>
        </select>
      </div>

      {/* Number of Employees */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          Number of Employees *
        </label>
        <input
          type="number"
          value={formData.numberOfEmployees || ''}
          onChange={(e) => handleInputChange('numberOfEmployees', e.target.value)}
          placeholder="Enter number of employees"
          min="1"
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        />
      </div>

      {/* Location / Region */}
      <div>
        <label className="block text-gray-300 text-sm font-medium mb-2">
          Location / Region *
        </label>
        <input
          type="text"
          value={formData.location || ''}
          onChange={(e) => handleInputChange('location', e.target.value)}
          placeholder="Enter your location or region"
          className="w-full bg-[#2a2a2a] text-white px-4 py-3 rounded-md border border-[#3a3a3a] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          required
        />
      </div>
    </div>
  );
}

export default Step1OrgDetails;
