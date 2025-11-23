import React, { useState, useContext } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import logo from "../../assets/logo.png";
import ProgressBar from "../../components/auth/ProgressBar";
import Step1OrgDetails from "../../components/auth/Step1OrgDetails";
import Step2Survey from "../../components/auth/Step2Survey";
import Step3AdminSetup from "../../components/auth/Step3AdminSetup";
import Step4Review from "../../components/auth/Step4Review";
import { adminSignup } from "../../services/authService";
import { AuthContext } from "../../context/AuthContext";

function SignUp() {
  const { setToken, setUser } = useContext(AuthContext);
  const [currentStep, setCurrentStep] = useState(1);
  const totalSteps = 4;
  const [formData, setFormData] = useState({});
  const [isLoading, setIsLoading] = useState(false);
  const [submitError, setSubmitError] = useState(null);
  const navigate = useNavigate();

  const handleNext = () => {
    if (currentStep < totalSteps) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handlePrevious = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleSubmit = async (finalFormData) => {
    setIsLoading(true);
    setSubmitError(null);
    
    try {
      // Transform frontend field names to backend expected format
      const transformedData = {
        // Organization data (already correct)
        organizationName: finalFormData.organizationName,
        industryType: finalFormData.industryType,
        numberOfEmployees: parseInt(finalFormData.numberOfEmployees),
        location: finalFormData.location,
        
        // Survey data - fix field names and values
        mfaUsage: finalFormData.mfaUsage === 'yes' ? 'Yes' : 'No',
        trainingFrequency: finalFormData.trainingFrequency,
        dedicatedSecurityTeam: finalFormData.itTeam === 'yes' ? 'Yes' : 
                              finalFormData.itTeam === 'no' ? 'No' : 
                              finalFormData.itTeam === 'outsourced' ? 'Outsourced' : 'No',
        securityTools: finalFormData.securityTools || [],
        incidentLast12Months: finalFormData.securityIncident === 'yes' ? 'Yes' : 'No',
        
        // Admin account data (updated to use separate first/last names)
        adminFirstName: finalFormData.adminFirstName,
        adminLastName: finalFormData.adminLastName,
        adminEmail: finalFormData.adminEmail,
        username: finalFormData.username,
        password: finalFormData.password,
        confirmPassword: finalFormData.confirmPassword
      };
      
      console.log('Transformed data for API:', transformedData);
      
      // Call the admin signup API
      const response = await adminSignup(transformedData);
      
      // Handle success
      if (response.data.success) {
        // Store authentication token and user data
        if (response.data.authentication?.token) {
          const token = response.data.authentication.token;
          const userID = response.data.user.userID;
          const role = response.data.user.role;
          
          // Store in localStorage
          localStorage.setItem("token", token);
          localStorage.setItem("userID", userID);
          localStorage.setItem("role", role);
          
          // Update AuthContext state immediately
          setToken(token);
          setUser({ userID, role });
        }
        
        // Store risk assessment data for dashboard
        const riskAssessment = response.data.risk_assessment;
        if (riskAssessment) {
          localStorage.setItem("riskAssessment", JSON.stringify(riskAssessment));
        }
        
        // Show success message with risk assessment
        toast.success(
          `Account created successfully! Your organization's security risk level is ${riskAssessment.risk_level} (${riskAssessment.risk_score}/100).`,
          { autoClose: 5000 }
        );
        
        // Show recommendations if any
        if (riskAssessment.recommendations?.length > 0) {
          toast.info(
            `Security recommendations: ${riskAssessment.recommendations.slice(0, 2).join(', ')}`,
            { autoClose: 7000 }
          );
        }
        
        // Navigate to admin dashboard after short delay (SECURITYADMIN role)
        setTimeout(() => {
          navigate("/admin/dashboard");
        }, 2000);
      } else {
        throw new Error(response.data.message || "Account creation failed");
      }
    } catch (error) {
      console.error("Admin signup error:", error);
      
      // Handle specific error cases
      if (error.response?.status === 400) {
        const errorData = error.response.data;
        if (errorData.error === "Email already registered") {
          setSubmitError("This email address is already registered. Please use a different email or try logging in.");
        } else if (errorData.error === "Username already taken") {
          setSubmitError("This username is already taken. Please choose a different username.");
        } else if (errorData.error === "Validation failed") {
          const validationErrors = Object.values(errorData.details).flat().join(', ');
          setSubmitError(`Please fix the following errors: ${validationErrors}`);
        } else {
          setSubmitError(errorData.message || "Invalid input. Please check your information and try again.");
        }
      } else if (error.response?.status === 500) {
        setSubmitError("Server error occurred. Please try again later or contact support.");
      } else if (error.code === 'NETWORK_ERROR' || !error.response) {
        setSubmitError("Unable to connect to server. Please check your internet connection and try again.");
      } else {
        setSubmitError("An unexpected error occurred. Please try again.");
      }
      
      toast.error("Account creation failed. Please check the error message below.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="relative min-h-screen bg-[#111111] flex flex-col justify-center items-center px-4 py-16">
      
      {/* Logo and Title */}
      <div className="absolute top-12 left-1/2 transform -translate-x-1/2 flex items-center space-x-3">
        <img src={logo} alt="CyberNest Logo" className="h-16" />
        <h1 className="text-white text-2xl font-normal">CyberNest Academy</h1>
      </div>

      {/* Multi-Step Form Container */}
      <div className="w-full max-w-2xl bg-[#1a1a1a] rounded-lg p-8 shadow-lg mt-24">
        <h2 className="text-white text-2xl text-center mb-8">Create Your Organization Account</h2>
        
        {/* Progress Indicator */}
        <ProgressBar currentStep={currentStep} totalSteps={totalSteps} />

        {/* Error Display */}
        {submitError && (
          <div className="mb-6 p-4 bg-red-600/20 border border-red-600 rounded-lg">
            <p className="text-red-300 text-sm">{submitError}</p>
          </div>
        )}

        {/* Loading Overlay */}
        {isLoading && (
          <div className="mb-6 p-4 bg-blue-600/20 border border-blue-600 rounded-lg">
            <div className="flex items-center space-x-3">
              <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-400"></div>
              <p className="text-blue-300 text-sm">Creating your account and calculating security risk assessment...</p>
            </div>
          </div>
        )}

        {/* Step Content */}
        <div className="min-h-[400px]">
          {currentStep === 1 && (
            <Step1OrgDetails formData={formData} setFormData={setFormData} />
          )}
          {currentStep === 2 && (
            <Step2Survey formData={formData} setFormData={setFormData} />
          )}
          {currentStep === 3 && (
            <Step3AdminSetup formData={formData} setFormData={setFormData} />
          )}
          {currentStep === 4 && (
            <Step4Review formData={formData} onSubmit={handleSubmit} setFormData={setFormData} isLoading={isLoading} />
          )}
        </div>

        {/* Navigation Buttons */}
        <div className="flex justify-between mt-8">
          <button
            onClick={handlePrevious}
            disabled={currentStep === 1 || isLoading}
            className={`px-6 py-3 rounded-md ${
              currentStep === 1 || isLoading
                ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                : 'bg-gray-700 text-white hover:bg-gray-600'
            } transition`}
          >
            Previous
          </button>
          
          {/* Only show Next button if not on the last step (Step4 has its own submit button) */}
          {currentStep < totalSteps && (
            <button
              onClick={handleNext}
              disabled={isLoading}
              className={`px-6 py-3 rounded-md ${
                isLoading
                  ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                  : 'bg-blue-600 text-white hover:bg-blue-700'
              } transition`}
            >
              Next
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

export default SignUp;
