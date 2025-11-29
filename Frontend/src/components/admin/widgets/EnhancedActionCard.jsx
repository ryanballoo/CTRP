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
      bg: 'bg-gradient-to-r from-slate-900 to-blue-950',
      hoverBg: 'hover:from-slate-800 hover:to-blue-900',
      button: 'bg-blue-700 hover:bg-blue-800',
      text: 'text-gray-300'
    },
    green: {
      bg: 'bg-gradient-to-r from-slate-900 to-green-950',
      hoverBg: 'hover:from-slate-800 hover:to-green-900', 
      button: 'bg-green-700 hover:bg-green-800',
      text: 'text-gray-300'
    },
    purple: {
      bg: 'bg-gradient-to-r from-slate-900 to-purple-950',
      hoverBg: 'hover:from-slate-800 hover:to-purple-900',
      button: 'bg-purple-700 hover:bg-purple-800', 
      text: 'text-gray-300'
    }
  };

  const colors = colorClasses[color] || colorClasses.blue;

  return (
    <div 
      className={`
        ${colors.bg} ${colors.hoverBg} 
        p-6 rounded-lg relative overflow-hidden border border-slate-600/20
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