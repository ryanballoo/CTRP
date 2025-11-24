// Frontend/src/components/user/training/ModuleHeader.jsx
import React from "react";
import { Link } from "react-router-dom";
import ProgressBar from "./ProgressBar";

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
 * Module header component for training module details
 * Displays module title, description, metadata, and progress
 * 
 * @param {Object} module - Module data object
 * @param {Object} progress - User progress data
 * @param {Object} colorTheme - Color theme object
 * @param {string} backLink - Link to navigate back (default: "/modules")
 * @param {string} backLabel - Label for back navigation
 */
const ModuleHeader = ({ 
  module, 
  progress = {}, 
  colorTheme,
  backLink = "/modules",
  backLabel = "Training Modules"
}) => {
  if (!module) return null;

  const completedLessons = progress.lessonsCompleted || [];
  const isModuleCompleted = progress.completed;
  const hasStarted = progress.startedAt;
  const progressPercent = module.lessons?.length > 0 ? 
    (completedLessons.length / module.lessons.length) * 100 : 0;

  return (
    <div className="mb-6">
      {/* Breadcrumb Navigation */}
      <nav className="flex items-center space-x-2 text-sm text-gray-400 mb-4">
        <Link 
          to={backLink} 
          className="hover:text-white transition-colors focus:outline-none focus:text-white"
          aria-label={`Back to ${backLabel}`}
        >
          {backLabel}
        </Link>
        <span>/</span>
        <span className="text-white">{module.title}</span>
      </nav>

      {/* Module Header Card */}
      <div className={`bg-gradient-to-r ${getColorGradient(module.color)} rounded-lg p-6 shadow-lg border border-slate-600/20`}>
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1">
            <h1 className={`text-3xl font-bold ${colorTheme.text} mb-2`}>
              {module.title}
            </h1>
            <p className={`${colorTheme.text} opacity-90 mb-4 text-lg leading-relaxed`}>
              {module.description}
            </p>
            
            {/* Module Metadata */}
            <div className="flex flex-wrap items-center gap-6">
              <div className="flex items-center space-x-2">
                <svg 
                  className={`w-5 h-5 ${colorTheme.text} opacity-75`} 
                  fill="none" 
                  stroke="currentColor" 
                  viewBox="0 0 24 24"
                  aria-hidden="true"
                >
                  <path 
                    strokeLinecap="round" 
                    strokeLinejoin="round" 
                    strokeWidth={2} 
                    d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" 
                  />
                </svg>
                <span className={`${colorTheme.text} opacity-75`}>
                  {module.lessons?.length || 0} lessons
                </span>
              </div>
              
              <div className="flex items-center space-x-2">
                <svg 
                  className={`w-5 h-5 ${colorTheme.text} opacity-75`} 
                  fill="none" 
                  stroke="currentColor" 
                  viewBox="0 0 24 24"
                  aria-hidden="true"
                >
                  <path 
                    strokeLinecap="round" 
                    strokeLinejoin="round" 
                    strokeWidth={2} 
                    d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" 
                  />
                </svg>
                <span className={`${colorTheme.text} opacity-75`}>
                  {module.estimatedTime} minutes
                </span>
              </div>
              
              <div className="flex items-center space-x-2">
                <svg 
                  className={`w-5 h-5 ${colorTheme.text} opacity-75`} 
                  fill="none" 
                  stroke="currentColor" 
                  viewBox="0 0 24 24"
                  aria-hidden="true"
                >
                  <path 
                    strokeLinecap="round" 
                    strokeLinejoin="round" 
                    strokeWidth={2} 
                    d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" 
                  />
                </svg>
                <span className={`${colorTheme.text} opacity-75 capitalize`}>
                  {module.difficulty}
                </span>
              </div>

              {module.quiz?.questions?.length > 0 && (
                <div className="flex items-center space-x-2">
                  <svg 
                    className={`w-5 h-5 ${colorTheme.text} opacity-75`} 
                    fill="none" 
                    stroke="currentColor" 
                    viewBox="0 0 24 24"
                    aria-hidden="true"
                  >
                    <path 
                      strokeLinecap="round" 
                      strokeLinejoin="round" 
                      strokeWidth={2} 
                      d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" 
                    />
                  </svg>
                  <span className={`${colorTheme.text} opacity-75`}>
                    {module.quiz.questions.length} interactive quiz questions
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* Completion Badge */}
          {isModuleCompleted && (
            <div className="flex items-center space-x-2 text-green-300 bg-green-900/30 px-4 py-2 rounded-full">
              <svg 
                className="w-6 h-6" 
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
              <span className="font-semibold">Completed</span>
            </div>
          )}
        </div>

        {/* Progress Bar */}
        {hasStarted && (
          <div className="mt-6">
            <ProgressBar
              progress={progressPercent}
              current={completedLessons.length}
              total={module.lessons?.length || 0}
              label="lessons"
              colorTheme={{ bg: "bg-white" }}
              size="md"
              showPercentage={true}
              className="text-white"
            />
            
            {/* Quiz Score Display */}
            {progress.quizScore !== null && progress.quizScore !== undefined && (
              <div className="mt-3 flex items-center justify-between">
                <span className={`text-sm ${colorTheme.text} opacity-75`}>
                  Interactive Quiz Score:
                </span>
                <span className={`text-sm font-semibold ${colorTheme.text}`}>
                  {progress.quizScore}%
                </span>
              </div>
            )}

            {/* Last Activity */}
            {progress.lastUpdated && (
              <div className="mt-2">
                <span className={`text-xs ${colorTheme.text} opacity-60`}>
                  Last activity: {new Date(progress.lastUpdated).toLocaleDateString()}
                </span>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default ModuleHeader;