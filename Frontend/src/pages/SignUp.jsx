import React, { useState } from "react";
import logo from "../assets/logo.png";

function SignUp() {
  const [currentStep, setCurrentStep] = useState(1);
  const totalSteps = 4;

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
        
        {/* Current Step Display */}
        <div className="text-center mb-6">
          <span className="text-gray-400">Step {currentStep} of {totalSteps}</span>
        </div>

        {/* Step Content Placeholder */}
        <div className="min-h-[400px] flex items-center justify-center">
          <p className="text-white text-lg">Step {currentStep}</p>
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
