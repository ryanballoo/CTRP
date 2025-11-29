// Frontend/src/components/user/training/ProgressBar.jsx
import React from "react";

/**
 * Reusable progress bar component for training modules
 * Shows visual progress with customizable colors and labels
 * 
 * @param {number} progress - Progress percentage (0-100)
 * @param {number} current - Current completed items
 * @param {number} total - Total items
 * @param {string} label - Label for what's being tracked (e.g., "lessons", "questions")
 * @param {Object} colorTheme - Color theme object with bg property
 * @param {string} size - Size variant: 'sm', 'md', 'lg'
 * @param {boolean} showPercentage - Whether to show percentage text
 * @param {string} className - Additional CSS classes
 */
const ProgressBar = ({ 
  progress = 0, 
  current = 0, 
  total = 0, 
  label = "items",
  colorTheme = { bg: "bg-blue-500" },
  size = "md",
  showPercentage = false,
  className = ""
}) => {
  // Ensure progress is within valid range
  const normalizedProgress = Math.max(0, Math.min(100, progress));
  
  // Size variants
  const sizeClasses = {
    sm: "h-1",
    md: "h-2", 
    lg: "h-3"
  };
  
  const textSizeClasses = {
    sm: "text-xs",
    md: "text-sm",
    lg: "text-base"
  };

  return (
    <div className={`w-full ${className}`}>
      {/* Progress labels */}
      <div className="flex justify-between items-center mb-2">
        <span className={`${textSizeClasses[size]} text-gray-400 capitalize`}>
          {label} Progress
        </span>
        <div className="flex items-center space-x-2">
          {showPercentage && (
            <span className={`${textSizeClasses[size]} font-semibold text-white`}>
              {Math.round(normalizedProgress)}%
            </span>
          )}
          <span className={`${textSizeClasses[size]} text-gray-400`}>
            {current}/{total} {label}
          </span>
        </div>
      </div>

      {/* Progress bar container */}
      <div className={`w-full bg-gray-700 rounded-full ${sizeClasses[size]} overflow-hidden`}>
        <div 
          className={`${colorTheme.bg} ${sizeClasses[size]} rounded-full transition-all duration-500 ease-out`}
          style={{ width: `${normalizedProgress}%` }}
          role="progressbar"
          aria-valuenow={normalizedProgress}
          aria-valuemin="0"
          aria-valuemax="100"
          aria-label={`${label} progress: ${current} of ${total} completed (${Math.round(normalizedProgress)}%)`}
        />
      </div>

      {/* Optional completion message */}
      {normalizedProgress === 100 && (
        <div className="flex items-center justify-center mt-2">
          <svg 
            className="w-4 h-4 text-green-400 mr-1" 
            fill="currentColor" 
            viewBox="0 0 20 20"
            aria-hidden="true"
          >
            <path 
              fillRule="evenodd" 
              d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" 
              clipRule="evenodd" 
            />
          </svg>
          <span className={`${textSizeClasses[size]} text-green-400 font-medium`}>
            All {label} completed!
          </span>
        </div>
      )}
    </div>
  );
};

export default ProgressBar;