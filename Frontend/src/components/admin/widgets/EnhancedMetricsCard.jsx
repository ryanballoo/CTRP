import React, { useState, useEffect } from 'react';

const EnhancedMetricsCard = ({ 
  title, 
  description, 
  value, 
  icon: IconComponent, 
  color = 'blue',
  trend,
  onClick 
}) => {
  const [displayValue, setDisplayValue] = useState(0);
  const [isHovered, setIsHovered] = useState(false);

  // Animated counter effect
  useEffect(() => {
    if (typeof value === 'number') {
      let startValue = 0;
      const increment = value / 30; // 30 steps for smooth animation
      const timer = setInterval(() => {
        startValue += increment;
        if (startValue >= value) {
          setDisplayValue(value);
          clearInterval(timer);
        } else {
          setDisplayValue(Math.floor(startValue));
        }
      }, 50);

      return () => clearInterval(timer);
    } else {
      setDisplayValue(value);
    }
  }, [value]);

  const colorClasses = {
    blue: {
      bg: 'bg-blue-600',
      hoverBg: 'hover:bg-blue-700',
      icon: 'text-blue-200',
      text: 'text-blue-100',
      number: 'text-white'
    },
    green: {
      bg: 'bg-green-600', 
      hoverBg: 'hover:bg-green-700',
      icon: 'text-green-200',
      text: 'text-green-100',
      number: 'text-white'
    },
    red: {
      bg: 'bg-red-600',
      hoverBg: 'hover:bg-red-700', 
      icon: 'text-red-200',
      text: 'text-red-100',
      number: 'text-white'
    }
  };

  const colors = colorClasses[color] || colorClasses.blue;

  return (
    <div 
      className={`
        ${colors.bg} ${colors.hoverBg} 
        p-6 rounded-lg cursor-pointer relative
        transform transition-all duration-300 ease-in-out
        ${isHovered ? 'scale-105 shadow-2xl' : 'shadow-lg'}
        ${onClick ? 'hover:scale-105' : ''}
      `}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      onClick={onClick}
    >
      {/* Header with icon and title */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-3">
          {IconComponent && (
            <div className={`p-2 rounded-lg bg-white bg-opacity-20`}>
              <IconComponent className={`w-6 h-6 ${colors.icon}`} />
            </div>
          )}
          <h4 className="text-lg font-semibold text-white">{title}</h4>
        </div>
        
        {/* Trend indicator */}
        {trend && (
          <div className={`text-sm font-medium ${
            trend.direction === 'up' ? 'text-green-200' : 
            trend.direction === 'down' ? 'text-red-200' : 'text-gray-200'
          }`}>
            {trend.direction === 'up' ? '↗' : trend.direction === 'down' ? '↘' : '→'} {trend.value}
          </div>
        )}
      </div>

      {/* Description */}
      <p className={`${colors.text} text-sm mb-4 leading-relaxed`}>
        {description}
      </p>

      {/* Value display */}
      <div className="flex items-end justify-between">
        <div className={`text-3xl font-bold ${colors.number} transition-all duration-300`}>
          {typeof displayValue === 'number' ? displayValue.toLocaleString() : displayValue}
        </div>
        
        {/* Animated pulse effect */}
        {isHovered && (
          <div className="w-3 h-3 bg-white rounded-full animate-pulse opacity-70"></div>
        )}
      </div>

      {/* Hover overlay effect */}
      <div className={`
        absolute inset-0 bg-white opacity-0 rounded-lg pointer-events-none
        transition-opacity duration-300
        ${isHovered ? 'opacity-5' : ''}
      `} />
    </div>
  );
};

export default EnhancedMetricsCard;