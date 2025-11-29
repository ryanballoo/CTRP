import React, { useState, useEffect, useContext } from "react";
import { useNavigate } from "react-router-dom";
import Sidebar from "../../components/user/Sidebar";
import ModuleCard from "../../components/user/training/ModuleCard";
import QuizSlide from "../../components/user/trainingmodcomponents/QuizSlide";
import { trainingModulesService, COLOR_THEMES } from "../../services/trainingModules";
import { quizService } from "../../services/quizService";
import { trainingAPI } from "../../services/trainingAPI";
import api from "../../services/apiService";
import NotificationWrapper from "../../components/common/NotificationWrapper";
import { AuthContext } from "../../context/AuthContext";
import jwtDecode from "jwt-decode";

function TrainingModules() {
  console.log('🏗️ TrainingModules component loaded');
  const { user, token } = useContext(AuthContext);
  const navigate = useNavigate();
  const [modules, setModules] = useState([]);
  const [userProgress, setUserProgress] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Quiz states
  const [activeModule, setActiveModule] = useState(null);
  const [showQuiz, setShowQuiz] = useState(false);
  const [showResults, setShowResults] = useState(false);
  const [quizResults, setQuizResults] = useState(null);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [userAnswers, setUserAnswers] = useState([]);
  const [quizStartTime, setQuizStartTime] = useState(null);
  
  const loadModulesAndProgress = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const modulesResponse = await trainingAPI.getModules();
      const modulesList = modulesResponse.modules;
      setModules(modulesList);
      
      const progressResponse = await trainingAPI.getUserProgress();
      setUserProgress(progressResponse.progress || {});
      
    } catch (err) {
      setError('Failed to load training modules. Please try again.');
      console.error('Error loading modules:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadModulesAndProgress();
  }, [user]);

  const startQuiz = () => {
    setShowQuiz(true);
    setCurrentQuestionIndex(0);
    setUserAnswers([]);
    setQuizStartTime(Date.now());
  };

  const handleQuizAnswer = (answerIndex) => {
    const newAnswers = [...userAnswers, answerIndex];
    setUserAnswers(newAnswers);
    
    if (currentQuestionIndex < activeModule.quiz.questions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    } else {
      // Quiz completed, submit results
      submitQuizResults(newAnswers);
    }
  };

  const submitQuizResults = async (answers) => {
    try {
      const completionTime = Math.floor((Date.now() - quizStartTime) / 1000);
      const quizData = {
        moduleId: activeModule.id.toString(),
        answers: answers,
        completionTime: completionTime
      };
      
      const response = await quizService.submitQuizResult(quizData);
      
      // Show results
      alert(`Quiz completed!\nScore: ${response.score}/${response.totalQuestions}\nPercentage: ${response.percentage}%\nPassed: ${response.passed ? 'Yes' : 'No'}`);
      
      // Reset quiz state
      setShowQuiz(false);
      setCurrentQuestionIndex(0);
      setUserAnswers([]);
      
      // Reload progress
      loadModulesAndProgress();
    } catch (error) {
      console.error('❌ Quiz submission error:', error);
      alert('Quiz submission failed: ' + error.message);
    }
  };

  const backToModules = () => {
    setActiveModule(null);
    setShowQuiz(false);
    setCurrentQuestionIndex(0);
    setUserAnswers([]);
  };

  return (
    <div className="flex min-h-screen bg-[#0a0f1c]">
      <Sidebar />
      <NotificationWrapper />
      <div className="flex-1 p-6 ml-64">
        <div className="max-w-7xl mx-auto pb-8">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-white mb-4">Training Modules</h1>
            <p className="text-gray-400 text-lg">
              Enhance your cybersecurity skills with our comprehensive training modules
            </p>
            <button 
              onClick={() => {
                localStorage.clear();
                window.location.reload();
              }}
              className="mt-4 bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded text-sm"
            >
              Reset All Progress
            </button>
          </div>

          {loading && (
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
            </div>
          )}

          {error && (
            <div className="bg-red-900/20 border border-red-500 rounded-lg p-6 text-center mb-8">
              <p className="text-red-400 mb-4">{error}</p>
              <button
                onClick={loadModulesAndProgress}
                className="bg-red-600 hover:bg-red-700 px-4 py-2 rounded-lg transition-colors"
              >
                Try Again
              </button>
            </div>
          )}

          {!loading && !error && (
            <>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20 hover:from-slate-800 hover:to-slate-900 transition-all duration-300 cursor-pointer group">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-3">
                      <div className="p-2 rounded-lg bg-white bg-opacity-20">
                        <svg className="w-6 h-6 text-blue-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                        </svg>
                      </div>
                      <h4 className="text-lg font-semibold text-white">Total Modules</h4>
                    </div>
                  </div>
                  <div className="text-3xl font-bold text-white">{modules.length}</div>
                  <div className="text-sm text-blue-100 mt-1">Available for training</div>
                </div>
                
                <div className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20 hover:from-slate-800 hover:to-slate-900 transition-all duration-300 cursor-pointer group">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-3">
                      <div className="p-2 rounded-lg bg-white bg-opacity-20">
                        <svg className="w-6 h-6 text-green-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                      </div>
                      <h4 className="text-lg font-semibold text-white">Completed</h4>
                    </div>
                  </div>
                  <div className="text-3xl font-bold text-white">
                    {Object.values(userProgress).filter(p => p.completed).length}
                  </div>
                  <div className="text-sm text-green-100 mt-1">Modules finished</div>
                </div>
                
                <div className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20 hover:from-slate-800 hover:to-slate-900 transition-all duration-300 cursor-pointer group">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-3">
                      <div className="p-2 rounded-lg bg-white bg-opacity-20">
                        <svg className="w-6 h-6 text-yellow-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                      </div>
                      <h4 className="text-lg font-semibold text-white">In Progress</h4>
                    </div>
                  </div>
                  <div className="text-3xl font-bold text-white">
                    {Object.values(userProgress).filter(p => p.startedAt && !p.completed).length}
                  </div>
                  <div className="text-sm text-yellow-100 mt-1">Currently learning</div>
                </div>
              </div>

              {showResults ? (
                /* Results Page */
                <div className="bg-gradient-to-r from-slate-900 to-slate-950 rounded-lg p-6 border border-slate-600/20">
                  <div className="text-center">
                    <div className={`text-6xl mb-4 ${quizResults.passed ? 'text-green-500' : 'text-red-500'}`}>
                      {quizResults.passed ? '🎉' : '📚'}
                    </div>
                    <h2 className="text-2xl font-bold text-white mb-4">
                      {quizResults.passed ? 'Congratulations!' : 'Keep Learning!'}
                    </h2>
                    <p className="text-gray-300 mb-6">
                      You completed the {activeModule.title} quiz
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
                    
                    <button
                      onClick={() => {
                        setShowResults(false);
                        setQuizResults(null);
                        setActiveModule(null);
                        setCurrentQuestionIndex(0);
                        setUserAnswers([]);
                        loadModulesAndProgress();
                      }}
                      className="bg-blue-500 hover:bg-blue-600 text-blue-100 px-8 py-3 rounded-lg font-semibold transition-colors"
                    >
                      Back to Modules
                    </button>
                  </div>
                </div>
              ) : showQuiz ? (
                /* Quiz Interface */
                <div className="bg-gradient-to-r from-slate-900 to-slate-950 rounded-lg p-6 border border-slate-600/20">
                  <div className="mb-6">
                    <div className="flex justify-between items-center mb-4">
                      <button
                        onClick={() => {
                          setShowQuiz(false);
                          setActiveModule(null);
                          setCurrentQuestionIndex(0);
                          setUserAnswers([]);
                        }}
                        className="text-gray-400 hover:text-white transition-colors"
                      >
                        ← Back to Modules
                      </button>
                      <div className="text-gray-400">
                        Question {currentQuestionIndex + 1} of {activeModule.quiz.questions.length}
                      </div>
                    </div>
                    
                    <h2 className="text-2xl font-bold text-white mb-6">
                      {activeModule.quiz.questions[currentQuestionIndex].question}
                    </h2>
                  </div>
                  
                  <div className="space-y-3">
                    {activeModule.quiz.questions[currentQuestionIndex].options.map((option, index) => (
                      <button
                        key={index}
                        onClick={() => {
                          const newAnswers = [...userAnswers, index];
                          setUserAnswers(newAnswers);
                          
                          if (currentQuestionIndex < activeModule.quiz.questions.length - 1) {
                            setCurrentQuestionIndex(currentQuestionIndex + 1);
                          } else {
                            // Quiz completed - submit
                            const completionTime = Math.floor((Date.now() - quizStartTime) / 1000);
                            const quizData = {
                              moduleId: activeModule.id.toString(),
                              answers: newAnswers,
                              completionTime: completionTime
                            };
                            
                            quizService.submitQuizResult(quizData)
                              .then(response => {
                                setQuizResults(response);
                                setShowQuiz(false);
                                setShowResults(true);
                              })
                              .catch(error => {
                                console.error('❌ Quiz submission error:', error);
                                alert('Quiz submission failed: ' + error.message);
                              });
                          }
                        }}
                        className="w-full text-left p-4 bg-gray-800 hover:bg-gray-700 text-white rounded-lg transition-all duration-300 hover:scale-[1.02] hover:shadow-lg border border-gray-600/20"
                      >
                        <span className="font-semibold mr-3">{String.fromCharCode(65 + index)}.</span>
                        {option}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
modules.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {modules.map(module => (
                    <ModuleCard
                      key={module.id}
                      module={{
                        ...module,
                        colorTheme: COLOR_THEMES[module.color] || COLOR_THEMES.blue
                      }}
                      progress={userProgress[module.id] || {}}
                    />
                  ))}
                </div>
              ) : (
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
                  <h3 className="text-xl font-semibold text-white mb-2">No Training Modules Available</h3>
                  <p className="text-gray-400">Check back later for new training content.</p>
                </div>
              )
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default TrainingModules;