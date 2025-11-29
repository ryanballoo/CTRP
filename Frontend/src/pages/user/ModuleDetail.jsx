// Frontend/src/pages/user/ModuleDetail.jsx
import React, { useState, useEffect, useCallback, useContext } from "react";
import { useParams, useNavigate } from "react-router-dom";
import Sidebar from "../../components/user/Sidebar";
import { AuthContext } from "../../context/AuthContext";
import ModuleHeader from "../../components/user/training/ModuleHeader";
import LessonView from "../../components/user/training/LessonView";
import QuizView from "../../components/user/training/QuizView";
import FillBlankSlide from "../../components/user/trainingmodcomponents/FillBlankSlide";
import QuizSlide from "../../components/user/trainingmodcomponents/QuizSlide";
import ResultScreen from "../../components/user/trainingmodcomponents/ResultScreen";
import PhishingImageSlide from "../../components/user/trainingmodcomponents/PhishingImageSlide";
import RichTextLesson from "../../components/user/trainingmodcomponents/RichTextLesson";
//training module 2 imports - Social Engineering Awareness module
import SEIntroSlide from "../../components/user/trainingmodcomponents/SEIntroSlide";
import SEFillBlankSlide from "../../components/user/trainingmodcomponents/SEFillBlankSlide"
import SEQuizSlide from "../../components/user/trainingmodcomponents/SEQuizSlide";
import SEResultScreen from "../../components/user/trainingmodcomponents/SEResultScreen";
//training module 3 imports - Password module
import PasswordIntroSlide from "../../components/user/trainingmodcomponents/PasswordIntroSlide";
import PasswordQuizSlide from "../../components/user/trainingmodcomponents/PasswordQuizSlide";
import PasswordFillBlankSlide from "../../components/user/trainingmodcomponents/PasswordFillBlankSlide";
import PasswordScenarioSlide from "../../components/user/trainingmodcomponents/PasswordScenarioSlide";
import PasswordResultScreen from "../../components/user/trainingmodcomponents/PasswordResultScreen";

import { trainingModulesService, COLOR_THEMES } from "../../services/trainingModules";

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

const ModuleDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useContext(AuthContext);
  const [currentImageIndex, setCurrentImageIndex] = useState(0);
  const [module, setModule] = useState(null);
  const [progress, setProgress] = useState({});
  const [currentView, setCurrentView] = useState('overview'); // 'overview', 'lesson', 'quiz'
  const [currentLessonIndex, setCurrentLessonIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [currentSlide, setCurrentSlide] = useState(1);
  const [score, setScore] = useState(0);
  const [totalSlides, setTotalSlides] = useState(0);

  const handleNextSlide = (isCorrect) => {
   if (isCorrect) setScore((prev) => prev + 1);
   setCurrentSlide((prev) => prev + 1);
  };

  const handleRestartSlides = () => {
   setCurrentSlide(1);
   setScore(0);
  };

  // Get actual user ID from auth context
  const userId = user?.userID || user?.email || user?.id || 'anonymous';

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
      // All lessons completed, navigate to quiz URL
      navigate(`/modules/${id}/quiz`);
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
            <ModuleHeader
              module={null}
              progress={{}}
              colorTheme={{ bg: "bg-red-500", text: "text-red-100" }}
              backLink="/modules"
              backLabel="Training Modules"
            />
            <div className="bg-red-900/20 border border-red-500 rounded-lg p-6 text-center">
              <p className="text-red-400 mb-4">{error || 'Module not found'}</p>
              <button
                onClick={() => window.history.back()}
                className="bg-red-600 hover:bg-red-700 px-4 py-2 rounded-lg transition-colors"
              >
                Back to Training Modules
              </button>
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

  return (
    <div className="flex min-h-screen bg-[#0a0f1c]">
      <Sidebar />
      <div className="flex-1 p-6 ml-64">
        <div className="max-w-7xl mx-auto pb-8">
          {/* Module Header */}
          <ModuleHeader
            module={module}
            progress={progress}
            colorTheme={colorTheme}
            backLink="/modules"
            backLabel="Training Modules"
          />

          {/* Navigation tabs */}
          <div className="flex space-x-4 mb-6">
            <button
              onClick={() => setCurrentView('overview')}
              className={`px-4 py-2 rounded-lg transition-all duration-300 transform hover:scale-105 ${
                currentView === 'overview' 
                  ? `bg-gradient-to-r ${getColorGradient(module.color)} ${colorTheme.text} shadow-lg` 
                  : 'bg-gradient-to-r from-slate-800 to-slate-900 text-gray-300 hover:text-white hover:shadow-lg'
              }`}
            >
              Overview
            </button>
            <button
              onClick={() => setCurrentView('lesson')}
              disabled={!progress.startedAt}
              className={`px-4 py-2 rounded-lg transition-all duration-300 transform hover:scale-105 ${
                currentView === 'lesson' 
                  ? `bg-gradient-to-r ${getColorGradient(module.color)} ${colorTheme.text} shadow-lg` 
                  : progress.startedAt 
                    ? 'bg-gradient-to-r from-slate-800 to-slate-900 text-gray-300 hover:text-white hover:shadow-lg' 
                    : 'bg-gradient-to-r from-slate-800 to-slate-900 text-gray-500 cursor-not-allowed opacity-50'
              }`}
            >
              Lessons
            </button>
            <button
              onClick={() => {
                if (completedLessons.length >= module.lessons.length) {
                  navigate(`/modules/${id}/quiz`);
                } else {
                  setCurrentView('quiz');
                }
              }}
              disabled={completedLessons.length < module.lessons.length}
              className={`px-4 py-2 rounded-lg transition-all duration-300 transform hover:scale-105 ${
                currentView === 'quiz' 
                  ? `bg-gradient-to-r ${getColorGradient(module.color)} ${colorTheme.text} shadow-lg` 
                  : completedLessons.length >= module.lessons.length
                    ? 'bg-gradient-to-r from-slate-800 to-slate-900 text-gray-300 hover:text-white hover:shadow-lg' 
                    : 'bg-gradient-to-r from-slate-800 to-slate-900 text-gray-500 cursor-not-allowed opacity-50'
              }`}
            >
              Interactive Quiz
            </button>

          </div>

          {/* Content area */}
          <div className="bg-gradient-to-r from-slate-900 to-slate-950 rounded-lg border border-slate-600/20 p-6">
            {currentView === 'overview' && (
              <OverviewView 
                module={module}
                progress={progress}
                onStart={startModule}
                colorTheme={colorTheme}
              />
            )}

            {currentView === 'lesson' && (
              <div className="space-y-6">
  {module.lessons.map((lesson, idx) => {
    const isActive = currentLessonIndex === idx;
    const isCompleted = progress.lessonsCompleted?.includes(lesson.id);

    return (
      <div
        key={lesson.id}
        className={`rounded-lg border p-6 transition-colors ${
          isCompleted
            ? 'bg-green-900/20 border-green-600'
            : isActive
            ? 'bg-blue-900/20 border-blue-600'
            : 'bg-gray-800 border-gray-700'
        }`}
      >
        <div
          className="cursor-pointer flex justify-between items-center"
          onClick={() => {
            if (!isCompleted) completeLesson(lesson.id);
            setCurrentLessonIndex(idx);
          }}
        >
          <div>
            <h4 className="font-semibold text-lg text-white">{idx + 1}. {lesson.title}</h4>
            <p className="text-sm text-gray-400">{lesson.duration} minutes</p>
          </div>
          <span className="text-sm font-medium text-white">
            {isCompleted ? 'Completed' : isActive ? 'Reading...' : 'Click to read'}
          </span>
        </div>

        {isActive && (
          <div className="mt-6 pt-6 border-t border-gray-700">
            <div className="prose prose-invert max-w-none mb-6">
              <RichTextLesson
                lesson={lesson}
                onNext={navigateToNextLesson}
                showButton={true}
                isLastLesson={idx === module.lessons.length - 1}
              />
            </div>
          </div>
        )}
      </div>
    );
  })}
</div>

)}

            {currentView === 'quiz' && (
              <QuizView
                quiz={module.quiz}
                progress={progress}
                onSubmit={submitQuiz}
                colorTheme={colorTheme}
              />
            )}

            {currentView === 'interactive' && module.slideFlow && (
              <div>
                <h2 className="text-2xl font-bold text-white mb-6">
                  Interactive: {module.title}
                </h2>

            {/* Load the current slide */}
            {(() => {
              const currentSlideData = module.slideFlow[currentSlide - 1];

              if (!currentSlideData) return (
                <p className="text-gray-400">No slides available.</p>
              );

              switch (currentSlideData.type) {
                case "fill-blank":
                  return (
                    <FillBlankSlide
                      question={currentSlideData.question}
                      correctAnswer={currentSlideData.correctAnswer}
                      onSubmit={(isCorrect) => handleNextSlide(isCorrect)}
                    />
                  );

                case "quiz":
                  return (
                    <QuizSlide
                       question={currentSlideData.question}
                       options={currentSlideData.options}
                       correctAnswer={currentSlideData.correctAnswer}
                       onSubmit={(isCorrect) => handleNextSlide(isCorrect)}
                    />
                );

                // ADD THIS MISSING CASE:
                  case "phishing-images":
  return (
    <PhishingImageSlide
      onSubmit={(isCorrect) => {
        if (isCorrect) setScore((prev) => prev + 1);
        // Do NOT advance currentSlide here; let onNext handle it after feedback
      }}
      onNext={() => {
        if (currentImageIndex < currentSlideData.totalImages - 1) {
          setCurrentImageIndex(currentImageIndex + 1);
        } else {
          setCurrentSlide(currentSlide + 1);
        }
      }}
      onBack={() => {
        if (currentImageIndex > 0) {
          setCurrentImageIndex(currentImageIndex - 1);
        }
      }}
      currentIndex={currentImageIndex}
      totalImages={currentSlideData.totalImages}
    />
  );

                case "result":
                  return (
                    <ResultScreen
                      message={currentSlideData.message}
                      score={score}
                      total={module.slideFlow.length + 5}
                      onRetry={() => {
                        setScore(0);
                        setCurrentSlide(1);
                      }}
                      onNextModule={handleRestartSlides}
                    />
                  );

                 //Social Engineering Slides for Social Engineering Module
                case "intro":
                  return( <SEIntroSlide onNext={() => setCurrentSlide(2)} />);

                case "se-fill-blank":
                  return (
                      <SEFillBlankSlide
                        question={currentSlideData.question}
                        correctAnswer={currentSlideData.correctAnswer}
                        onSubmit={(isCorrect) => handleNextSlide(isCorrect)}
                      />
                  );


                case "se-quiz":
                  return (
                      <SEQuizSlide
                        question={currentSlideData.question}
                        options={currentSlideData.options}
                        correctAnswer={currentSlideData.correctAnswer}
                        onSubmit={(isCorrect) => handleNextSlide(isCorrect)}
                      />
                  );
                
                case "se-result":
                  return (
                      <SEResultScreen
                        score={score}
                        total={totalSlides || module.slideFlow?.length - 2}
                        onRestart={handleRestartSlides}
                        onNext={handleRestartSlides}
                      />
                  );

                case "password-intro":
                  return <PasswordIntroSlide onNext={() => setCurrentSlide(currentSlide + 1)} />;

                case "password-quiz":
                  return (
                      <PasswordQuizSlide
                      question={currentSlideData.question}
                      options={currentSlideData.options}
                      correctAnswer={currentSlideData.correctAnswer}
                      onSubmit={(isCorrect) => handleNextSlide(isCorrect)}
                      />
                  );

                case "password-fillblank":
                  return (
                      <PasswordFillBlankSlide
                      question={currentSlideData.question}
                      correctAnswer={currentSlideData.correctAnswer}
                      onSubmit={(isCorrect) => handleNextSlide(isCorrect)}
                      />
                  );

                case "password-scenario":
                  return <PasswordScenarioSlide onSubmit={(isCorrect) => handleNextSlide(isCorrect)} />;

                case "password-result":
                  return (
                      <PasswordResultScreen
                      score={score}
                      total={totalSlides || module.slideFlow?.length - 2}
                      onRestart={handleRestartSlides}
                      />
                  );

                default:
                  return <p className="text-gray-400">Unknown slide type.</p>;
              }
            })()}
          </div>
        )}

          </div>
        </div>
      </div>
    </div>
  );
};

// Overview component - keeping inline for now since it's simple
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
        <h3 className="text-lg font-semibold text-white mb-4">Interactive Quiz</h3>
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
            px-8 py-3 rounded-lg font-semibold transition-all duration-300 group
            bg-gradient-to-r ${getColorGradient(module.color)} ${colorTheme.text}
            transform hover:scale-105 hover:shadow-xl
            focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-slate-900 focus:ring-white
          `}
        >
          <div className="flex items-center justify-center space-x-2">
            <span>{hasStarted ? 'Continue Module' : 'Start Module'}</span>
            <div className="w-2 h-2 bg-white rounded-full opacity-0 group-hover:opacity-100 transition-opacity"></div>
          </div>
        </button>
      </div>
    </div>
  );
};

export default ModuleDetail;