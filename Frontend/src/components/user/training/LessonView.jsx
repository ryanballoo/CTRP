// Frontend/src/components/user/training/LessonView.jsx
import React from "react";

/**
 * Enhanced lesson view component for training modules
 * Displays individual lesson content with navigation and completion tracking
 * 
 * @param {Object} lesson - Lesson data object
 * @param {number} lessonIndex - Current lesson index (0-based)
 * @param {number} totalLessons - Total number of lessons
 * @param {boolean} isCompleted - Whether current lesson is completed
 * @param {Function} onNext - Handler for next lesson navigation
 * @param {Function} onPrevious - Handler for previous lesson navigation
 * @param {Object} colorTheme - Color theme object
 * @param {boolean} canNavigateNext - Whether next navigation is enabled
 * @param {boolean} canNavigatePrevious - Whether previous navigation is enabled
 */
const LessonView = ({ 
  lesson, 
  lessonIndex, 
  totalLessons, 
  isCompleted, 
  onNext, 
  onPrevious, 
  colorTheme,
  canNavigateNext = true,
  canNavigatePrevious = true
}) => {
  if (!lesson) {
    return (
      <div className="text-center py-12">
        <div className="text-gray-500 mb-4">
          <svg 
            className="w-16 h-16 mx-auto mb-4" 
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
          >
            <path 
              strokeLinecap="round" 
              strokeLinejoin="round" 
              strokeWidth={2} 
              d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" 
            />
          </svg>
        </div>
        <h3 className="text-xl font-semibold text-white mb-2">Lesson not found</h3>
        <p className="text-gray-400">This lesson could not be loaded.</p>
      </div>
    );
  }

  const isFirstLesson = lessonIndex === 0;
  const isLastLesson = lessonIndex === totalLessons - 1;

  return (
    <div className="max-w-4xl mx-auto">
      {/* Lesson Header */}
      <div className="flex items-center justify-between mb-8">
        <div className="flex-1">
          <div className="flex items-center space-x-3 mb-2">
            <h2 className="text-2xl font-bold text-white">
              {lesson.title}
            </h2>
            {isCompleted && (
              <div className="flex items-center space-x-1 text-green-400">
                <svg 
                  className="w-5 h-5" 
                  fill="currentColor" 
                  viewBox="0 0 20 20"
                  aria-label="Lesson completed"
                >
                  <path 
                    fillRule="evenodd" 
                    d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" 
                    clipRule="evenodd" 
                  />
                </svg>
                <span className="text-sm font-medium">Completed</span>
              </div>
            )}
          </div>
          
          <div className="flex items-center space-x-4 text-sm text-gray-400">
            <span>
              Lesson {lessonIndex + 1} of {totalLessons}
            </span>
            {lesson.duration && (
              <span className="flex items-center space-x-1">
                <svg 
                  className="w-4 h-4" 
                  fill="none" 
                  stroke="currentColor" 
                  viewBox="0 0 24 24"
                >
                  <path 
                    strokeLinecap="round" 
                    strokeLinejoin="round" 
                    strokeWidth={2} 
                    d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" 
                  />
                </svg>
                <span>{lesson.duration} minutes</span>
              </span>
            )}
          </div>
        </div>

        {/* Progress indicator */}
        <div className="flex items-center space-x-2">
          <div className="flex space-x-1">
            {Array.from({ length: totalLessons }, (_, index) => (
              <div
                key={index}
                className={`w-2 h-2 rounded-full ${
                  index === lessonIndex 
                    ? colorTheme.bg 
                    : index < lessonIndex 
                      ? 'bg-green-500' 
                      : 'bg-gray-600'
                }`}
                aria-label={`Lesson ${index + 1} ${
                  index === lessonIndex 
                    ? '(current)' 
                    : index < lessonIndex 
                      ? '(completed)' 
                      : '(not started)'
                }`}
              />
            ))}
          </div>
        </div>
      </div>

      {/* Lesson Content */}
      <div className="bg-gray-800 rounded-lg p-8 mb-8">
        <div className="prose prose-invert prose-lg max-w-none">
          {/* Split content by paragraphs for better readability */}
          {lesson.content.split('\n\n').map((paragraph, index) => (
            <p key={index} className="text-gray-300 leading-relaxed mb-4 last:mb-0">
              {paragraph}
            </p>
          ))}
        </div>

        {/* Key Points Section (if available) */}
        {lesson.keyPoints && lesson.keyPoints.length > 0 && (
          <div className="mt-8 p-6 bg-gray-700 rounded-lg">
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
              <svg 
                className="w-5 h-5 mr-2 text-yellow-400" 
                fill="currentColor" 
                viewBox="0 0 20 20"
              >
                <path 
                  fillRule="evenodd" 
                  d="M3 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 4a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" 
                  clipRule="evenodd" 
                />
              </svg>
              Key Points
            </h3>
            <ul className="space-y-2">
              {lesson.keyPoints.map((point, index) => (
                <li key={index} className="flex items-start space-x-2">
                  <span className={`inline-block w-1.5 h-1.5 rounded-full ${colorTheme.bg} mt-2 flex-shrink-0`} />
                  <span className="text-gray-300">{point}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Resources Section (if available) */}
        {lesson.resources && lesson.resources.length > 0 && (
          <div className="mt-8 p-6 bg-gray-700 rounded-lg">
            <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
              <svg 
                className="w-5 h-5 mr-2 text-blue-400" 
                fill="none" 
                stroke="currentColor" 
                viewBox="0 0 24 24"
              >
                <path 
                  strokeLinecap="round" 
                  strokeLinejoin="round" 
                  strokeWidth={2} 
                  d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" 
                />
              </svg>
              Additional Resources
            </h3>
            <div className="space-y-2">
              {lesson.resources.map((resource, index) => (
                <a
                  key={index}
                  href={resource.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center space-x-2 text-blue-400 hover:text-blue-300 transition-colors"
                >
                  <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path 
                      fillRule="evenodd" 
                      d="M12.586 4.586a2 2 0 112.828 2.828l-3 3a2 2 0 01-2.828 0 1 1 0 00-1.414 1.414 4 4 0 005.656 0l3-3a4 4 0 00-5.656-5.656l-1.5 1.5a1 1 0 101.414 1.414l1.5-1.5zm-5 5a2 2 0 012.828 0 1 1 0 101.414-1.414 4 4 0 00-5.656 0l-3 3a4 4 0 105.656 5.656l1.5-1.5a1 1 0 10-1.414-1.414l-1.5 1.5a2 2 0 11-2.828-2.828l3-3z" 
                      clipRule="evenodd" 
                    />
                  </svg>
                  <span>{resource.title}</span>
                </a>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Navigation Controls */}
      <div className="flex items-center justify-between">
        <button
          onClick={onPrevious}
          disabled={isFirstLesson || !canNavigatePrevious}
          className={`
            flex items-center space-x-2 px-6 py-3 rounded-lg font-medium transition-colors
            ${isFirstLesson || !canNavigatePrevious
              ? 'bg-gray-700 text-gray-400 cursor-not-allowed' 
              : 'bg-gray-700 text-white hover:bg-gray-600 focus:outline-none focus:ring-2 focus:ring-gray-500'
            }
          `}
          aria-label={isFirstLesson ? 'No previous lesson' : 'Go to previous lesson'}
        >
          <svg 
            className="w-4 h-4" 
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
          >
            <path 
              strokeLinecap="round" 
              strokeLinejoin="round" 
              strokeWidth={2} 
              d="M15 19l-7-7 7-7" 
            />
          </svg>
          <span>Previous</span>
        </button>

        <div className="flex items-center space-x-4">
          {!isCompleted && (
            <div className="text-sm text-gray-400 bg-gray-800 px-4 py-2 rounded-lg">
              Click "Next" to mark as completed
            </div>
          )}

          <button
            onClick={onNext}
            disabled={!canNavigateNext}
            className={`
              flex items-center space-x-2 px-6 py-3 rounded-lg font-semibold transition-colors
              ${!canNavigateNext
                ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                : `${colorTheme.bg} ${colorTheme.hover} ${colorTheme.text} focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 focus:ring-white`
              }
            `}
            aria-label={isLastLesson ? 'Complete lesson and take quiz' : 'Complete lesson and continue'}
          >
            <span>
              {isLastLesson ? 'Complete & Take Quiz' : 'Next Lesson'}
            </span>
            <svg 
              className="w-4 h-4" 
              fill="none" 
              stroke="currentColor" 
              viewBox="0 0 24 24"
            >
              <path 
                strokeLinecap="round" 
                strokeLinejoin="round" 
                strokeWidth={2} 
                d="M9 5l7 7-7 7" 
              />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
};

export default LessonView;