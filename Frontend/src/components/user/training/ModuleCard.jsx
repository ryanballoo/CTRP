// Frontend/src/components/user/training/ModuleCard.jsx
import React from "react";
import { Link } from "react-router-dom";

/**
 * Get color-specific gradient classes
 */
const getColorGradient = (color) => {
  const gradients = {
    blue: 'from-blue-600 to-blue-800',
    red: 'from-red-600 to-red-800', 
    green: 'from-green-600 to-green-800',
    orange: 'from-orange-600 to-orange-800',
    purple: 'from-purple-600 to-purple-800',
    yellow: 'from-yellow-600 to-yellow-800',
    darkblue: 'from-blue-800 to-blue-900',
    teal: 'from-teal-600 to-teal-800'
  };
  return gradients[color] || 'from-slate-600 to-slate-800';
};

/**
 * Reusable training module card component
 * Displays module information with progress indication
 * 
 * @param {Object} module - Module data object
 * @param {Object} progress - User progress for this module
 */
const ModuleCard = ({ module, progress = {} }) => {
  const {
    id,
    title,
    description,
    estimatedTime,
    difficulty,
    colorTheme
  } = module;

  const isCompleted = progress.completed || false;
  const hasStarted = progress.startedAt !== null && progress.startedAt !== undefined;
  const lessonsCompleted = progress.lessonsCompleted || [];
  const totalLessons = module.lessons ? module.lessons.length : 0;
  const progressPercent = totalLessons > 0 ? (lessonsCompleted.length / totalLessons) * 100 : 0;
  
  const cardGradient = getColorGradient(module.color);

  return (
    <div className="bg-gradient-to-r from-slate-900 to-slate-950 rounded-lg border border-slate-600/20 overflow-hidden transition-all duration-300 hover:shadow-2xl hover:transform hover:scale-105 flex flex-col h-full group">
      {/* Header with color theme */}
      <div className={`bg-gradient-to-r ${cardGradient} p-6 transition-colors duration-200`}>
        <div className="flex items-center justify-between mb-2">
          <h3 className={`text-xl font-semibold ${colorTheme.text}`}>
            {title}
          </h3>
          {isCompleted && (
            <div 
              className="w-6 h-6 rounded-full bg-white flex items-center justify-center"
              aria-label="Module completed"
            >
              <svg 
                className="w-4 h-4 text-green-600" 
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
            </div>
          )}
        </div>
        
        <p className={`text-sm ${colorTheme.text} opacity-90`}>
          Estimated Time: {estimatedTime} minutes
        </p>
      </div>

      {/* Content */}
      <div className="p-6 flex flex-col flex-1">
        {/* Description with fixed height */}
        <div className="mb-4 h-20 overflow-hidden">
          <p className="text-gray-300 text-sm leading-relaxed">
            {description}
          </p>
        </div>

        {/* Progress bar - fixed height section */}
        <div className="mb-4 h-16">
          {hasStarted && (
            <div>
              <div className="flex justify-between items-center mb-1">
                <span className="text-sm text-gray-400">Progress</span>
                <span className="text-sm text-gray-400">
                  {lessonsCompleted.length}/{totalLessons} lessons
                </span>
              </div>
              <div className="w-full bg-gray-700 rounded-full h-2">
                <div 
                  className={`${colorTheme.bg} h-2 rounded-full transition-all duration-300`}
                  style={{ width: `${progressPercent}%` }}
                  role="progressbar"
                  aria-valuenow={progressPercent}
                  aria-valuemin="0"
                  aria-valuemax="100"
                  aria-label={`Module progress: ${Math.round(progressPercent)}%`}
                />
              </div>
            </div>
          )}
        </div>

        {/* Module metadata */}
        <div className="flex items-center justify-between mb-4">
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-700 text-gray-300">
            {difficulty}
          </span>
          <span className="text-sm text-gray-400">
            {totalLessons} lesson{totalLessons !== 1 ? 's' : ''}
          </span>
        </div>

        {/* Action button - pushed to bottom with margin-top auto */}
        <div className="mt-auto">
          <Link
            to={`/modules/${id}`}
            className={`
              block w-full text-center py-3 px-4 rounded-lg font-medium transition-all duration-300
              bg-gradient-to-r ${cardGradient} ${colorTheme.text}
              transform group-hover:scale-105 hover:shadow-lg
              focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-slate-900 focus:ring-white
            `}
            aria-label={`${isCompleted ? 'Review' : hasStarted ? 'Continue' : 'Start'} ${title} module`}
          >
            <div className="flex items-center justify-center space-x-2">
              <span>{isCompleted ? 'Review Module' : hasStarted ? 'Continue Module' : 'Start Module'}</span>
              <div className="w-2 h-2 bg-white rounded-full opacity-0 group-hover:opacity-100 transition-opacity"></div>
            </div>
          </Link>
        </div>
      </div>
    </div>
  );
};

export default ModuleCard;