import React from "react";

function Step4Review({ formData, onSubmit, setFormData, isLoading }) {
  const handleSubmit = () => {
    // Placeholder function for form submission
    console.log('Form submitted with data:', formData);
    onSubmit(formData);
  };

  return (
    <div className="space-y-6">
      <h3 className="text-white text-xl font-medium mb-6">Review & Confirmation</h3>
      <p className="text-gray-300 mb-6">Please review your information before submitting:</p>
      
      {/* Organization Details Review */}
      <div className="bg-[#2a2a2a] rounded-lg p-4 border border-[#3a3a3a]">
        <h4 className="text-white font-medium mb-3">Organization Details</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
          <div>
            <span className="text-gray-400">Organization Name:</span>
            <p className="text-white">{formData.organizationName || 'Not provided'}</p>
          </div>
          <div>
            <span className="text-gray-400">Industry Type:</span>
            <p className="text-white">{formData.industryType || 'Not provided'}</p>
          </div>
          <div>
            <span className="text-gray-400">Number of Employees:</span>
            <p className="text-white">{formData.numberOfEmployees || 'Not provided'}</p>
          </div>
          <div>
            <span className="text-gray-400">Location:</span>
            <p className="text-white">{formData.location || 'Not provided'}</p>
          </div>
        </div>
      </div>

      {/* Security Survey Review */}
      <div className="bg-[#2a2a2a] rounded-lg p-4 border border-[#3a3a3a]">
        <h4 className="text-white font-medium mb-3">Security Practices</h4>
        <div className="space-y-3 text-sm">
          <div>
            <span className="text-gray-400">Multi-Factor Authentication:</span>
            <p className="text-white">{formData.mfaUsage || 'Not provided'}</p>
          </div>
          <div>
            <span className="text-gray-400">Training Frequency:</span>
            <p className="text-white">
              {formData.trainingFrequency 
                ? formData.trainingFrequency.replace('-', ' ').replace(/\b\w/g, l => l.toUpperCase())
                : 'Not provided'
              }
            </p>
          </div>
          <div>
            <span className="text-gray-400">IT/Security Team:</span>
            <p className="text-white">
              {formData.itTeam 
                ? formData.itTeam.charAt(0).toUpperCase() + formData.itTeam.slice(1)
                : 'Not provided'
              }
            </p>
          </div>
          <div>
            <span className="text-gray-400">Security Tools:</span>
            <p className="text-white">
              {formData.securityTools && formData.securityTools.length > 0
                ? formData.securityTools.join(', ')
                : 'None selected'
              }
            </p>
          </div>
          <div>
            <span className="text-gray-400">Recent Security Incident:</span>
            <p className="text-white">{formData.securityIncident || 'Not provided'}</p>
          </div>
        </div>
      </div>

      {/* Admin Account Review */}
      <div className="bg-[#2a2a2a] rounded-lg p-4 border border-[#3a3a3a]">
        <h4 className="text-white font-medium mb-3">Admin Account</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
          <div>
            <span className="text-gray-400">Admin Name:</span>
            <p className="text-white">{formData.adminFirstName && formData.adminLastName ? `${formData.adminFirstName} ${formData.adminLastName}` : 'Not provided'}</p>
          </div>
          <div>
            <span className="text-gray-400">Admin Email:</span>
            <p className="text-white">{formData.adminEmail || 'Not provided'}</p>
          </div>
          <div>
            <span className="text-gray-400">Username:</span>
            <p className="text-white">{formData.username || 'Not provided'}</p>
          </div>
          <div>
            <span className="text-gray-400">Password:</span>
            <p className="text-white">{formData.password ? '••••••••' : 'Not provided'}</p>
          </div>
        </div>
      </div>

      {/* Terms and Conditions */}
      <div className="mt-6">
        <label className="flex items-start space-x-2">
        <input
          type="checkbox"
        checked={formData.agreedToTerms || false}
        onChange={(e) => setFormData({ ...formData, agreedToTerms: e.target.checked })}
        className="mt-1 h-4 w-4 accent-blue-600 cursor-pointer"
          />
      <span className="text-sm text-gray-700">
        I agree to the{" "}
      <a href="/terms" target="_blank" rel="noopener noreferrer" className="text-blue-600 underline">
        Terms and Conditions
        </a>{" "}
      and{" "}
      <a href="/privacy" target="_blank" rel="noopener noreferrer" className="text-blue-600 underline">
        Privacy Policy
      </a>{" "}
      of CyberNest Academy. I understand that this information will be used to set up our organization's
      cybersecurity training account.
        </span>
      </label>
      </div>


      {/* Submit Button */}
      <div className="pt-4">
        <button
          onClick={handleSubmit}
          disabled={!formData.agreedToTerms}
          className={`w-full py-3 px-4 rounded-lg text-white font-semibold transition 
         ${formData.agreedToTerms 
        ? 'bg-blue-600 hover:bg-blue-700 cursor-pointer' 
        : 'bg-gray-400 cursor-not-allowed'}`}
        >
          {isLoading ? 'Submitting...' : 'Submit'}
        </button>

        <p className="text-gray-400 text-xs text-center mt-2">
          By clicking submit, you confirm that all information provided is accurate.
        </p>
      </div>
    </div>
  );
}

export default Step4Review;
