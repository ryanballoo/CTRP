import React, { useState } from 'react';

const EnhancedActionCard = ({ 
  title, 
  description, 
  buttonText, 
  onClick,
  color = 'blue',
  isLoading = false 
}) => {
  const [isHovered, setIsHovered] = useState(false);

  const colorClasses = {
    blue: {
      bg: 'bg-blue-600',
      hoverBg: 'hover:bg-blue-700',
      button: 'bg-blue-700 hover:bg-blue-800',
      text: 'text-blue-100'
    },
    green: {
      bg: 'bg-green-600',
      hoverBg: 'hover:bg-green-700', 
      button: 'bg-green-700 hover:bg-green-800',
      text: 'text-green-100'
    },
    purple: {
      bg: 'bg-purple-600',
      hoverBg: 'hover:bg-purple-700',
      button: 'bg-purple-700 hover:bg-purple-800', 
      text: 'text-purple-100'
    }
  };

  const colors = colorClasses[color] || colorClasses.blue;

  return (
    <div 
      className={`
        ${colors.bg} ${colors.hoverBg} 
        p-6 rounded-lg relative overflow-hidden
        transform transition-all duration-300 ease-in-out
        ${isHovered ? 'scale-105 shadow-2xl' : 'shadow-lg'}
      `}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      {/* Background animated gradient */}
      <div className={`
        absolute inset-0 bg-gradient-to-br from-white to-transparent 
        opacity-0 transition-opacity duration-300
        ${isHovered ? 'opacity-5' : ''}
      `} />

      {/* Content */}
      <div className="relative z-10">
        {/* Title */}
        <h4 className="text-lg font-semibold text-white mb-3">
          {title}
        </h4>

        {/* Description */}
        <p className={`${colors.text} text-sm mb-6 leading-relaxed`}>
          {description}
        </p>

        {/* Action Button */}
        <button
          onClick={onClick}
          disabled={isLoading}
          className={`
            w-full ${colors.button} text-white py-3 px-4 rounded-lg text-sm font-medium
            transition-all duration-200 transform
            ${isLoading ? 'opacity-50 cursor-not-allowed' : 'hover:scale-105 active:scale-95'}
            focus:outline-none focus:ring-2 focus:ring-white focus:ring-opacity-50
          `}
        >
          {isLoading ? (
            <div className="flex items-center justify-center space-x-2">
              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              <span>Processing...</span>
            </div>
          ) : (
            buttonText
          )}
        </button>
      </div>

      {/* Hover indicator */}
      {isHovered && (
        <div className="absolute top-4 right-4 w-2 h-2 bg-white rounded-full animate-ping opacity-70"></div>
      )}

      {/* Loading overlay */}
      {isLoading && (
        <div className="absolute inset-0 bg-black bg-opacity-20 flex items-center justify-center">
          <div className="w-8 h-8 border-3 border-white border-t-transparent rounded-full animate-spin"></div>
        </div>
      )}
    </div>
  );
};

export default EnhancedActionCard;