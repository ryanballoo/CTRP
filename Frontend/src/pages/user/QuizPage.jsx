import React, { useState, useEffect, useContext } from "react";
import { useParams, useNavigate } from "react-router-dom";
import Sidebar from "../../components/user/Sidebar";
import ModuleHeader from "../../components/user/training/ModuleHeader";
import { trainingAPI } from "../../services/trainingAPI";
import { quizService } from "../../services/quizService";
import { trainingModulesService, COLOR_THEMES } from "../../services/trainingModules";
import { AuthContext } from "../../context/AuthContext";
import NotificationWrapper from "../../components/common/NotificationWrapper";
import nonphishing1 from "../../assets/training-images/nonphishing1.png";
import nonphishing2 from "../../assets/training-images/nonphishing2.png";
import nonphishing3 from "../../assets/training-images/nonphishing3.png";
import phishing1 from "../../assets/training-images/phishing1.png";
import phishing2 from "../../assets/training-images/phishing2.png";
import phishing3 from "../../assets/training-images/phishing3.png";
import phishing4 from "../../assets/training-images/phishing4.png";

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

function QuizPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useContext(AuthContext);
  const [module, setModule] = useState(null);
  const [progress, setProgress] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const userId = user?.userID || user?.email || user?.id || 'anonymous';
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [userAnswers, setUserAnswers] = useState([]);
  const [quizStartTime, setQuizStartTime] = useState(null);
  const [showResults, setShowResults] = useState(false);
  const [quizResults, setQuizResults] = useState(null);
  const [elapsedTime, setElapsedTime] = useState(0);

  useEffect(() => {
    if (!user) {
      navigate('/login');
      return;
    }
    loadModule();
  }, [id, user, navigate]);

  useEffect(() => {
    let interval;
    if (quizStartTime && !showResults) {
      interval = setInterval(() => {
        setElapsedTime(Math.floor((Date.now() - quizStartTime) / 1000));
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [quizStartTime, showResults]);

  const loadModule = async () => {
    try {
      setLoading(true);
      const moduleResponse = await trainingAPI.getModule(parseInt(id));
      const moduleData = moduleResponse.module;
      
      if (!moduleData || !moduleData.quiz) {
        setError('Quiz not found');
        return;
      }
      
      const progressResponse = await trainingAPI.getUserProgress(parseInt(id));
      const userProgress = progressResponse.progress;
      
      setModule(moduleData);
      setProgress(userProgress);
      setQuizStartTime(Date.now());
    } catch (err) {
      setError('Failed to load quiz');
      console.error('Error loading quiz:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAnswer = (answerIndex) => {
    const newAnswers = [...userAnswers, answerIndex];
    setUserAnswers(newAnswers);
    
    if (currentQuestionIndex < module.quiz.questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    } else {
      submitQuiz(newAnswers);
    }
  };

  const submitQuiz = async (answers) => {
    try {
      const completionTime = Math.floor((Date.now() - quizStartTime) / 1000);
      const quizData = {
        moduleId: id,
        answers: answers,
        completionTime: completionTime
      };
      
      const response = await quizService.submitQuizResult(quizData);
      setQuizResults(response);
      setShowResults(true);
    } catch (error) {
      console.error('❌ Quiz submission error:', error);
      alert('Quiz submission failed: ' + error.message);
    }
  };

  if (loading) {
    return (
      <div className="flex min-h-screen bg-[#0a0f1c]">
        <Sidebar />
        <NotificationWrapper />
        <div className="flex-1 p-6 ml-64">
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !module) {
    return (
      <div className="flex min-h-screen bg-[#0a0f1c]">
        <Sidebar />
        <NotificationWrapper />
        <div className="flex-1 p-6 ml-64">
          <div className="max-w-7xl mx-auto pb-8">
            <div className="bg-red-900/20 border border-red-500 rounded-lg p-6 text-center">
              <p className="text-red-400 mb-4">{error}</p>
              <button
                onClick={() => navigate('/modules')}
                className="bg-red-600 hover:bg-red-700 px-4 py-2 rounded-lg transition-colors"
              >
                Back to Modules
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const colorTheme = COLOR_THEMES?.[module?.color] || {
    bg: "bg-blue-500",
    hover: "hover:bg-blue-600",
    text: "text-blue-100"
  };

  const completedLessons = progress.lessonsCompleted || [];

  return (
    <div className="flex min-h-screen bg-[#0a0f1c]">
      <Sidebar />
      <NotificationWrapper />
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
              onClick={() => navigate(`/modules/${id}`)}
              className="bg-gradient-to-r from-slate-800 to-slate-900 text-gray-300 hover:text-white px-4 py-2 rounded-lg transition-all duration-300 transform hover:scale-105 hover:shadow-lg"
            >
              Overview
            </button>
            <button
              onClick={() => navigate(`/modules/${id}`)}
              className="bg-gradient-to-r from-slate-800 to-slate-900 text-gray-300 hover:text-white px-4 py-2 rounded-lg transition-all duration-300 transform hover:scale-105 hover:shadow-lg"
            >
              Lessons
            </button>
            <button
              className={`px-4 py-2 rounded-lg transition-all duration-300 transform hover:scale-105 bg-gradient-to-r ${getColorGradient(module?.color)} ${colorTheme.text} shadow-lg`}
            >
              Interactive Quiz
            </button>
          </div>
          <div className="bg-gradient-to-r from-slate-900 to-slate-950 rounded-lg border border-slate-600/20 p-6">
            {showResults ? (
              <div className="text-center">
                <div className={`text-6xl mb-4 ${quizResults.passed ? 'text-green-500' : 'text-red-500'}`}>
                  {quizResults.passed ? '🎉' : '📚'}
                </div>
                <h2 className="text-2xl font-bold text-white mb-4">
                  {quizResults.passed ? 'Congratulations!' : 'Keep Learning!'}
                </h2>
                <p className="text-gray-300 mb-6">
                  You completed the {module.title} quiz
                </p>
                
                <div className="grid grid-cols-2 gap-4 mb-6 max-w-md mx-auto">
                  <div className="bg-gray-800 rounded-lg p-4">
                    <div className="text-2xl font-bold text-white">{quizResults.score}</div>
                    <div className="text-gray-400">out of {quizResults.totalQuestions}</div>
                  </div>
                  <div className="bg-gray-800 rounded-lg p-4">
                    <div className={`text-2xl font-bold ${quizResults.passed ? 'text-green-500' : 'text-red-500'}`}>
                      {quizResults.percentage}%
                    </div>
                    <div className="text-gray-400">Score</div>
                  </div>
                </div>
                
                <div className={`text-lg font-semibold mb-6 ${quizResults.passed ? 'text-green-500' : 'text-red-500'}`}>
                  {quizResults.passed ? 'Passed!' : 'Failed'}
                </div>
                
                <div className="flex space-x-4 justify-center">
                  {!quizResults.passed && (
                    <button
                      onClick={() => {
                        setShowResults(false);
                        setQuizResults(null);
                        setCurrentQuestionIndex(0);
                        setUserAnswers([]);
                        // Keep the original quiz start time to continue timer
                      }}
                      className="bg-orange-500 hover:bg-orange-600 text-white px-8 py-3 rounded-lg font-semibold transition-colors"
                    >
                      Redo Quiz
                    </button>
                  )}
                  <button
                    onClick={() => navigate('/modules')}
                    className="bg-blue-500 hover:bg-blue-600 text-blue-100 px-8 py-3 rounded-lg font-semibold transition-colors"
                  >
                    Back to Modules
                  </button>
                </div>
              </div>
            ) : (
              <>
                <div className="mb-6">
                  <div className="flex justify-between items-center mb-4">
                    <button
                      onClick={() => navigate('/modules')}
                      className="text-gray-400 hover:text-white transition-colors"
                    >
                      ← Back to Modules
                    </button>
                    <div className="flex items-center space-x-4 text-gray-400">
                      <div>
                        Question {currentQuestionIndex + 1} of {module.quiz.questions.length}
                      </div>
                      <div className="text-blue-400">
                        ⏱️ {Math.floor(elapsedTime / 60)}:{(elapsedTime % 60).toString().padStart(2, '0')}
                      </div>
                    </div>
                  </div>
                  
                  <h2 className="text-2xl font-bold text-white mb-6">
                    {module.quiz.questions[currentQuestionIndex].question}
                  </h2>
                </div>
                
                {module.quiz.questions[currentQuestionIndex].type === 'image-question' && (
                  <div className="mb-6">
                    <div className="bg-black rounded-lg p-4 mb-6 border-2 border-gray-600">
                      <div className="flex justify-center">
                        <img
                          src={{
                            'nonphishing1.png': nonphishing1,
                            'nonphishing2.png': nonphishing2,
                            'nonphishing3.png': nonphishing3,
                            'phishing1.png': phishing1,
                            'phishing2.png': phishing2,
                            'phishing3.png': phishing3,
                            'phishing4.png': phishing4
                          }[module.quiz.questions[currentQuestionIndex].imagePath]}
                          alt="Email screenshot for analysis"
                          className="max-w-full max-h-[500px] object-contain rounded"
                        />
                      </div>
                    </div>
                  </div>
                )}
                
                {module.quiz.questions[currentQuestionIndex].type === 'fill-blank' ? (
                  <div className="space-y-4">
                    <input
                      type="text"
                      placeholder="Type your answer here..."
                      className="w-full p-4 bg-gray-800 text-white rounded-lg border border-gray-600 focus:border-blue-500 focus:outline-none"
                      onKeyPress={(e) => {
                        if (e.key === 'Enter') {
                          handleAnswer(e.target.value);
                        }
                      }}
                    />
                    <button
                      onClick={(e) => {
                        const input = e.target.parentElement.querySelector('input');
                        handleAnswer(input.value);
                      }}
                      className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-semibold transition-colors"
                    >
                      Submit Answer
                    </button>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {module.quiz.questions[currentQuestionIndex].options.map((option, index) => (
                      <button
                        key={index}
                        onClick={() => handleAnswer(index)}
                        className="w-full text-left p-4 bg-gray-800 hover:bg-gray-700 text-white rounded-lg transition-colors"
                      >
                        <span className="font-semibold mr-3">{String.fromCharCode(65 + index)}.</span>
                        {option}
                      </button>
                    ))}
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default QuizPage;