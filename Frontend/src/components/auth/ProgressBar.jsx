import React from "react";

function ProgressBar({ currentStep, totalSteps }) {
  const steps = [
    "Organization Details",
    "Security Survey", 
    "Admin Setup",
    "Review"
  ];

  return (
    <div className="w-full mb-8">
      {/* Step Labels */}
      <div className="flex justify-between mb-4">
        {steps.map((step, index) => (
          <div key={index} className="flex flex-col items-center">
            <div 
              className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                index + 1 <= currentStep 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-600 text-gray-400'
              }`}
            >
              {index + 1}
            </div>
            <span className={`text-xs mt-2 text-center max-w-20 ${
              index + 1 <= currentStep ? 'text-white' : 'text-gray-400'
            }`}>
              {step}
            </span>
          </div>
        ))}
      </div>
      
      {/* Progress Line */}
      <div className="relative">
        <div className="absolute top-1/2 left-0 w-full h-0.5 bg-gray-600 transform -translate-y-1/2"></div>
        <div 
          className="absolute top-1/2 left-0 h-0.5 bg-blue-600 transform -translate-y-1/2 transition-all duration-300"
          style={{ width: `${((currentStep - 1) / (totalSteps - 1)) * 100}%` }}
        ></div>
      </div>
    </div>
  );
}

export default ProgressBar;
