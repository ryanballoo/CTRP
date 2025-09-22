import React, { useState } from "react";
import logo from "../../assets/logo.png";
import ProgressBar from "../../components/auth/ProgressBar";
import Step1OrgDetails from "../../components/auth/Step1OrgDetails";
import Step2Survey from "../../components/auth/Step2Survey";
import Step3AdminSetup from "../../components/auth/Step3AdminSetup";
import Step4Review from "../../components/auth/Step4Review";

function SignUp() {
  const [currentStep, setCurrentStep] = useState(1);
  const totalSteps = 4;
  const [formData, setFormData] = useState({});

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

  const handleSubmit = (finalFormData) => {
    // Placeholder function for final form submission
    console.log('Final form submission:', finalFormData);
    alert('Organization account created successfully!');
    // Here you would typically make an API call to your backend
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
            <Step4Review formData={formData} onSubmit={handleSubmit} />
          )}
        </div>

        {/* Navigation Buttons */}
        <div className="flex justify-between mt-8">
          <button
            onClick={handlePrevious}
            disabled={currentStep === 1}
            className={`px-6 py-3 rounded-md ${
              currentStep === 1
                ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                : 'bg-gray-700 text-white hover:bg-gray-600'
            } transition`}
          >
            Previous
          </button>
          
          <button
            onClick={handleNext}
            disabled={currentStep === totalSteps}
            className={`px-6 py-3 rounded-md ${
              currentStep === totalSteps
                ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                : 'bg-blue-600 text-white hover:bg-blue-700'
            } transition`}
          >
            {currentStep === totalSteps ? 'Submit' : 'Next'}
          </button>
        </div>
      </div>
    </div>
  );
}

export default SignUp;
