// Frontend/src/pages/user/ModuleDetail.jsx
import React, { useState, useEffect, useCallback } from "react";
import { useParams, Link } from "react-router-dom";
import Sidebar from "../../components/user/Sidebar";
import { trainingModulesService, COLOR_THEMES } from "../../services/trainingModules";

const ModuleDetail = () => {
  const { id } = useParams();
  const [module, setModule] = useState(null);
  const [progress, setProgress] = useState({});
  const [currentView, setCurrentView] = useState('overview'); // 'overview', 'lesson', 'quiz'
  const [currentLessonIndex, setCurrentLessonIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Mock user ID - in real app this would come from auth context
  const userId = 'user-123';

  const loadModuleData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      const moduleData = trainingModulesService.getModule(parseInt(id));
      if (!moduleData) {
        setError('Module not found');
        return;
      }

      const userProgress = trainingModulesService.getProgress(userId, parseInt(id));
      
      setModule(moduleData);
      setProgress(userProgress);

      // Set initial view based on progress
      if (userProgress.startedAt && userProgress.lessonsCompleted?.length > 0) {
        setCurrentView('lesson');
        // Find the first incomplete lesson or default to first lesson
        const nextLessonIndex = moduleData.lessons.findIndex(
          lesson => !userProgress.lessonsCompleted.includes(lesson.id)
        );
        setCurrentLessonIndex(nextLessonIndex >= 0 ? nextLessonIndex : 0);
      }
    } catch (err) {
      setError('Failed to load module data');
      console.error('Error loading module:', err);
    } finally {
      setLoading(false);
    }
  }, [id, userId]);

  useEffect(() => {
    loadModuleData();
  }, [loadModuleData]);

  const startModule = () => {
    // Initialize progress if not started
    if (!progress.startedAt) {
      const initialProgress = {
        moduleId: parseInt(id),
        startedAt: new Date().toISOString(),
        lessonsCompleted: [],
        quizScore: null,
        quizAnswers: {},
        completed: false,
        completedAt: null
      };
      trainingModulesService.saveProgress(userId, parseInt(id), initialProgress);
      setProgress(initialProgress);
    }
    
    setCurrentView('lesson');
    setCurrentLessonIndex(0);
  };

  const completeLesson = (lessonId) => {
    const updatedProgress = { ...progress };
    if (!updatedProgress.lessonsCompleted.includes(lessonId)) {
      updatedProgress.lessonsCompleted.push(lessonId);
      trainingModulesService.markLessonComplete(userId, parseInt(id), lessonId);
      setProgress(updatedProgress);
    }
  };

  const navigateToNextLesson = () => {
    const currentLesson = module.lessons[currentLessonIndex];
    completeLesson(currentLesson.id);
    
    if (currentLessonIndex < module.lessons.length - 1) {
      setCurrentLessonIndex(currentLessonIndex + 1);
    } else {
      // All lessons completed, move to quiz
      setCurrentView('quiz');
    }
  };

  const navigateToPreviousLesson = () => {
    if (currentLessonIndex > 0) {
      setCurrentLessonIndex(currentLessonIndex - 1);
    }
  };

  const submitQuiz = (quizResults) => {
    trainingModulesService.saveQuizResults(userId, parseInt(id), quizResults);
    loadModuleData(); // Reload to get updated progress
    setCurrentView('overview');
  };

  if (loading) {
    return (
      <div className="flex">
        <Sidebar />
        <div className="flex-1 bg-[#111111] p-6">
          <div className="max-w-7xl mx-auto">
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !module) {
    return (
      <div className="flex">
        <Sidebar />
        <div className="flex-1 bg-[#111111] p-6">
          <div className="max-w-7xl mx-auto">
            <div className="bg-red-900/20 border border-red-500 rounded-lg p-6 text-center">
              <p className="text-red-400 mb-4">{error || 'Module not found'}</p>
              <Link
                to="/training-modules"
                className="bg-red-600 hover:bg-red-700 px-4 py-2 rounded-lg transition-colors"
              >
                Back to Training Modules
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const colorTheme = COLOR_THEMES?.[module.color] || {
    bg: "bg-blue-500",
    hover: "hover:bg-blue-600",
    text: "text-blue-100"
  };

  const completedLessons = progress.lessonsCompleted || [];
  const isModuleCompleted = progress.completed;
  const progressPercent = module.lessons.length > 0 ? (completedLessons.length / module.lessons.length) * 100 : 0;

  return (
    <div className="flex">
      <Sidebar />
      <div className="flex-1 bg-[#111111] p-6">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="mb-6">
            <nav className="flex items-center space-x-2 text-sm text-gray-400 mb-4">
              <Link to="/training-modules" className="hover:text-white transition-colors">
                Training Modules
              </Link>
              <span>/</span>
              <span className="text-white">{module.title}</span>
            </nav>

            <div className={`${colorTheme.bg} rounded-lg p-6 mb-6`}>
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h1 className={`text-3xl font-bold ${colorTheme.text} mb-2`}>
                    {module.title}
                  </h1>
                  <p className={`${colorTheme.text} opacity-90 mb-4`}>
                    {module.description}
                  </p>
                  <div className="flex items-center space-x-6">
                    <span className={`${colorTheme.text} opacity-75`}>
                      📚 {module.lessons.length} lessons
                    </span>
                    <span className={`${colorTheme.text} opacity-75`}>
                      ⏱ {module.estimatedTime} minutes
                    </span>
                    <span className={`${colorTheme.text} opacity-75`}>
                      📊 {module.difficulty}
                    </span>
                  </div>
                </div>

                {isModuleCompleted && (
                  <div className="flex items-center space-x-2 text-green-300">
                    <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                    </svg>
                    <span className="font-semibold">Completed</span>
                  </div>
                )}
              </div>

              {/* Progress bar */}
              {progress.startedAt && (
                <div className="mt-4">
                  <div className="flex justify-between items-center mb-2">
                    <span className={`text-sm ${colorTheme.text} opacity-75`}>Progress</span>
                    <span className={`text-sm ${colorTheme.text} opacity-75`}>
                      {completedLessons.length}/{module.lessons.length} lessons
                    </span>
                  </div>
                  <div className="w-full bg-white/20 rounded-full h-2">
                    <div 
                      className="bg-white h-2 rounded-full transition-all duration-300"
                      style={{ width: `${progressPercent}%` }}
                    />
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Navigation tabs */}
          <div className="flex space-x-4 mb-6">
            <button
              onClick={() => setCurrentView('overview')}
              className={`px-4 py-2 rounded-lg transition-colors ${
                currentView === 'overview' 
                  ? `${colorTheme.bg} ${colorTheme.text}` 
                  : 'bg-[#1a1a1a] text-gray-300 hover:text-white'
              }`}
            >
              Overview
            </button>
            <button
              onClick={() => setCurrentView('lesson')}
              disabled={!progress.startedAt}
              className={`px-4 py-2 rounded-lg transition-colors ${
                currentView === 'lesson' 
                  ? `${colorTheme.bg} ${colorTheme.text}` 
                  : progress.startedAt 
                    ? 'bg-[#1a1a1a] text-gray-300 hover:text-white' 
                    : 'bg-[#1a1a1a] text-gray-500 cursor-not-allowed'
              }`}
            >
              Lessons
            </button>
            <button
              onClick={() => setCurrentView('quiz')}
              disabled={completedLessons.length < module.lessons.length}
              className={`px-4 py-2 rounded-lg transition-colors ${
                currentView === 'quiz' 
                  ? `${colorTheme.bg} ${colorTheme.text}` 
                  : completedLessons.length >= module.lessons.length
                    ? 'bg-[#1a1a1a] text-gray-300 hover:text-white' 
                    : 'bg-[#1a1a1a] text-gray-500 cursor-not-allowed'
              }`}
            >
              Quiz
            </button>
          </div>

          {/* Content area */}
          <div className="bg-[#1a1a1a] rounded-lg p-6">
            {currentView === 'overview' && (
              <OverviewView 
                module={module}
                progress={progress}
                onStart={startModule}
                colorTheme={colorTheme}
              />
            )}

            {currentView === 'lesson' && (
              <LessonView
                lesson={module.lessons[currentLessonIndex]}
                lessonIndex={currentLessonIndex}
                totalLessons={module.lessons.length}
                isCompleted={completedLessons.includes(module.lessons[currentLessonIndex]?.id)}
                onNext={navigateToNextLesson}
                onPrevious={navigateToPreviousLesson}
                colorTheme={colorTheme}
              />
            )}

            {currentView === 'quiz' && (
              <QuizView
                quiz={module.quiz}
                progress={progress}
                onSubmit={submitQuiz}
                colorTheme={colorTheme}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

// Overview component
const OverviewView = ({ module, progress, onStart, colorTheme }) => {
  const completedLessons = progress.lessonsCompleted || [];
  const hasStarted = progress.startedAt !== null && progress.startedAt !== undefined;

  return (
    <div>
      <h2 className="text-2xl font-bold text-white mb-6">Module Overview</h2>
      
      {/* Lessons list */}
      <div className="mb-8">
        <h3 className="text-lg font-semibold text-white mb-4">Lessons</h3>
        <div className="space-y-3">
          {module.lessons.map((lesson, index) => {
            const isCompleted = completedLessons.includes(lesson.id);
            return (
              <div key={lesson.id} className="flex items-center p-4 bg-gray-800 rounded-lg">
                <div className="flex-shrink-0 mr-4">
                  {isCompleted ? (
                    <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center">
                      <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                    </div>
                  ) : (
                    <div className="w-6 h-6 bg-gray-600 rounded-full flex items-center justify-center">
                      <span className="text-sm text-gray-300">{index + 1}</span>
                    </div>
                  )}
                </div>
                <div className="flex-1">
                  <h4 className="font-semibold text-white">{lesson.title}</h4>
                  <p className="text-sm text-gray-400">{lesson.duration} minutes</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Quiz section */}
      <div className="mb-8">
        <h3 className="text-lg font-semibold text-white mb-4">Quiz</h3>
        <div className="p-4 bg-gray-800 rounded-lg">
          <p className="text-gray-300 mb-2">
            Test your knowledge with {module.quiz.questions.length} questions
          </p>
          <p className="text-sm text-gray-400">
            Complete all lessons to unlock the quiz
          </p>
        </div>
      </div>

      {/* Action button */}
      <div className="flex justify-center">
        <button
          onClick={onStart}
          className={`
            px-8 py-3 rounded-lg font-semibold transition-colors
            ${colorTheme.bg} ${colorTheme.hover} ${colorTheme.text}
            focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-[#1a1a1a] focus:ring-white
          `}
        >
          {hasStarted ? 'Continue Module' : 'Start Module'}
        </button>
      </div>
    </div>
  );
};

// Lesson component placeholder - will be enhanced in next step
const LessonView = ({ lesson, lessonIndex, totalLessons, isCompleted, onNext, onPrevious, colorTheme }) => {
  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">
          Lesson {lessonIndex + 1}: {lesson.title}
        </h2>
        <span className="text-sm text-gray-400">
          {lessonIndex + 1} of {totalLessons}
        </span>
      </div>

      <div className="prose prose-invert max-w-none mb-8">
        <p className="text-gray-300 text-lg leading-relaxed">
          {lesson.content}
        </p>
      </div>

      <div className="flex items-center justify-between">
        <button
          onClick={onPrevious}
          disabled={lessonIndex === 0}
          className={`
            px-4 py-2 rounded-lg transition-colors
            ${lessonIndex === 0 
              ? 'bg-gray-600 text-gray-400 cursor-not-allowed' 
              : 'bg-gray-700 text-white hover:bg-gray-600'
            }
          `}
        >
          Previous
        </button>

        <button
          onClick={onNext}
          className={`
            px-6 py-2 rounded-lg font-semibold transition-colors
            ${colorTheme.bg} ${colorTheme.hover} ${colorTheme.text}
          `}
        >
          {lessonIndex === totalLessons - 1 ? 'Take Quiz' : 'Next Lesson'}
        </button>
      </div>
    </div>
  );
};

// Quiz component placeholder - will be enhanced in next step
const QuizView = ({ quiz, progress, onSubmit, colorTheme }) => {
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [showResults, setShowResults] = useState(progress.quizScore !== null);

  const handleAnswerSelect = (questionId, selectedOption) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: selectedOption
    }));
  };

  const handleSubmitQuiz = () => {
    let score = 0;
    quiz.questions.forEach(question => {
      if (answers[question.id] === question.correctAnswer) {
        score++;
      }
    });

    const finalScore = Math.round((score / quiz.questions.length) * 100);
    onSubmit({ score: finalScore, answers });
    setShowResults(true);
  };

  if (showResults) {
    return (
      <div className="text-center">
        <h2 className="text-2xl font-bold text-white mb-4">Quiz Results</h2>
        <div className={`${colorTheme.bg} rounded-lg p-8 mb-6`}>
          <div className="text-6xl font-bold text-white mb-2">
            {progress.quizScore}%
          </div>
          <p className={`${colorTheme.text} text-lg`}>
            {progress.quizScore >= 80 ? 'Excellent work!' : 
             progress.quizScore >= 60 ? 'Good job!' : 
             'Keep studying and try again!'}
          </p>
        </div>
      </div>
    );
  }

  const currentQuestion = quiz.questions[currentQuestionIndex];

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">Module Quiz</h2>
        <span className="text-sm text-gray-400">
          Question {currentQuestionIndex + 1} of {quiz.questions.length}
        </span>
      </div>

      <div className="mb-8">
        <h3 className="text-lg font-semibold text-white mb-4">
          {currentQuestion.question}
        </h3>
        <div className="space-y-3">
          {currentQuestion.options.map((option, index) => (
            <button
              key={index}
              onClick={() => handleAnswerSelect(currentQuestion.id, index)}
              className={`
                w-full text-left p-4 rounded-lg border transition-colors
                ${answers[currentQuestion.id] === index
                  ? `${colorTheme.bg} border-transparent ${colorTheme.text}`
                  : 'bg-gray-800 border-gray-600 text-gray-300 hover:bg-gray-700'
                }
              `}
            >
              {option}
            </button>
          ))}
        </div>
      </div>

      <div className="flex items-center justify-between">
        <button
          onClick={() => setCurrentQuestionIndex(Math.max(0, currentQuestionIndex - 1))}
          disabled={currentQuestionIndex === 0}
          className={`
            px-4 py-2 rounded-lg transition-colors
            ${currentQuestionIndex === 0 
              ? 'bg-gray-600 text-gray-400 cursor-not-allowed' 
              : 'bg-gray-700 text-white hover:bg-gray-600'
            }
          `}
        >
          Previous
        </button>

        {currentQuestionIndex === quiz.questions.length - 1 ? (
          <button
            onClick={handleSubmitQuiz}
            disabled={Object.keys(answers).length < quiz.questions.length}
            className={`
              px-6 py-2 rounded-lg font-semibold transition-colors
              ${Object.keys(answers).length < quiz.questions.length
                ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                : `${colorTheme.bg} ${colorTheme.hover} ${colorTheme.text}`
              }
            `}
          >
            Submit Quiz
          </button>
        ) : (
          <button
            onClick={() => setCurrentQuestionIndex(Math.min(quiz.questions.length - 1, currentQuestionIndex + 1))}
            className={`
              px-6 py-2 rounded-lg font-semibold transition-colors
              ${colorTheme.bg} ${colorTheme.hover} ${colorTheme.text}
            `}
          >
            Next Question
          </button>
        )}
      </div>
    </div>
  );
};

export default ModuleDetail;