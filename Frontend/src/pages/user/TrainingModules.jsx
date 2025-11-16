import React, { useState, useEffect } from "react";
import FillBlankSlide from "../../components/user/trainingmodcomponents/FillBlankSlide";
import QuizSlide from "../../components/user/trainingmodcomponents/QuizSlide";
import ResultScreen from "../../components/user/trainingmodcomponents/ResultScreen"
import Sidebar from "../../components/user/Sidebar";
import ModuleCard from "../../components/user/training/ModuleCard";
import PhishingImageSlide from "../../components/user/trainingmodcomponents/PhishingImageSlide";
//training module 2 imports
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


import { trainingModulesService } from "../../services/trainingModules";
import NotificationWrapper from "../../components/common/NotificationWrapper";

function TrainingModules() {
  const [currentImageIndex, setCurrentImageIndex] = useState(0);
  const [modules, setModules] = useState([]);
  const [userProgress, setUserProgress] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  //state for Training flow
  const [activeModule, setActiveModule] = useState(null);
  const [showTrainingSlide, setShowTrainingSlide] = useState(false);
  const [currentSlide, setCurrentSlide] = useState(1); //1 = FillBlankSlide, 2 = QuizSlide, 3 = Result
  // eslint-disable-next-line no-unused-vars
  const [score, setScore] = useState(0);
  const [,] = useState(2); //total number of sides in the module for now

  useEffect(() => {
    loadModulesAndProgress();
  }, []);

  useEffect(() => {
    // Check if specific module should be opened from URL after modules are loaded
    if (modules.length > 0) {
      const urlParams = new URLSearchParams(window.location.search);
      const moduleId = urlParams.get('module');
      if (moduleId) {
        console.log('🎓 URL module ID:', moduleId);
        const module = modules.find(m => m.id === parseInt(moduleId));
        console.log('🎓 Found module:', module);
        if (module) {
          setActiveModule(module);
          setShowTrainingSlide(true);
          setCurrentSlide(1);
          setScore(0);
        }
      }
    }
  }, [modules]);

  const loadModulesAndProgress = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Load modules
      const modulesList = trainingModulesService.getModules();
      setModules(modulesList);
      
      // Load user progress for each module
      const progressData = {};
      modulesList.forEach(module => {
        progressData[module.id] = trainingModulesService.getProgress(module.id);
      });
      setUserProgress(progressData);
      
    } catch (err) {
      setError('Failed to load training modules. Please try again.');
      console.error('Error loading modules:', err);
    } finally {
      setLoading(false);
    }
  };

  //-----handle quiz navigation-----
  const handleSlideSubmit = (isCorrect) => {
    if (isCorrect) setScore((prev) => prev + 1);
    setCurrentSlide((prev) => prev + 1);
  };

  const handleRestart = () => {
      setCurrentSlide(1);
      setShowTrainingSlide(false);
  };

  return (
    <div className="flex min-h-screen bg-[#111111]">
      <Sidebar />
      <NotificationWrapper />
      <div className="flex-1 p-6 ml-64">
        <div className="max-w-7xl mx-auto pb-8">
          {/* Header */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-white mb-4">Training Modules</h1>
            <p className="text-gray-400 text-lg">
              Enhance your cybersecurity skills with our comprehensive training modules
            </p>
          </div>

          {/* Loading state */}
          {loading && (
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-white"></div>
            </div>
          )}

          {/* Error state */}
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

          {/* Content */}
          {!loading && !error && (
            <>
              {/* Statistics overview */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <div className="bg-[#1a1a1a] rounded-lg p-6">
                  <h3 className="text-lg font-semibold text-white mb-2">Total Modules</h3>
                  <p className="text-3xl font-bold text-blue-400">{modules.length}</p>
                </div>
                <div className="bg-[#1a1a1a] rounded-lg p-6">
                  <h3 className="text-lg font-semibold text-white mb-2">Completed</h3>
                  <p className="text-3xl font-bold text-green-400">
                    {Object.values(userProgress).filter(p => p.completed).length}
                  </p>
                </div>
                <div className="bg-[#1a1a1a] rounded-lg p-6">
                  <h3 className="text-lg font-semibold text-white mb-2">In Progress</h3>
                  <p className="text-3xl font-bold text-yellow-400">
                    {Object.values(userProgress).filter(p => p.startedAt && !p.completed).length}
                  </p>
                </div>
              </div>

              {/* Modules grid */}
              {modules.length > 0 && !showTrainingSlide ? (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {modules.map(module => (
                    <ModuleCard
                      key={module.id}
                      module={module}
                      progress={userProgress[module.id] || {}}
                      onClick={() => {
                        setActiveModule(module);
                        setShowTrainingSlide(true);
                        setCurrentSlide(1);
                        setScore(0);
                      }}
                    />
                  ))}
                </div>
              ) : !showTrainingSlide ? (
                /* Empty state */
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
              
            ) : (
              /*training slide flow*/
              <div className="mt-10">
                <button
                    onClick={handleRestart}
                    className="mb-4 bg-gray-700 hover:bg-gray-600 text-white px-4 py-2 rounded"
                >
                    Back to Modules
                </button>
                
                {/*dynamic slide rendering*/}
                {activeModule && activeModule.slideFlow && (
                    (() => {
                        const currentSlideData = activeModule.slideFlow[currentSlide - 1];

                        // ADD THIS FOR DEBUGGING:
                    console.log("Current slide data:", currentSlideData);
                    console.log("Current slide type:", currentSlideData?.type);
                    console.log("Current slide number:", currentSlide);
                    console.log("Total slides:", activeModule.slideFlow.length);

                        if(!currentSlideData) return <p className="text-white">No more slides available.</p>;

                        switch (currentSlideData.type) {
                            case "fill-blank":
                              return (
                                  <FillBlankSlide
                                    question={currentSlideData.question}
                                    correctAnswer={currentSlideData.correctAnswer}
                                    onSubmit={(isCorrect) => handleSlideSubmit(isCorrect)}
                                  />
                              );

                            case "quiz":
                              return (
                                  <QuizSlide
                                    question={currentSlideData.question}
                                    options={currentSlideData.options}
                                    correctAnswer={currentSlideData.correctAnswer}
                                    onSubmit={(isCorrect) => handleSlideSubmit(isCorrect)}
                                  />
                              );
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
                                    total={activeModule.slideFlow.length - 1}
                                    onRetry={() => {
                                    setScore(0);
                                    setCurrentSlide(1);
                                  }}
                                    onNextModule={handleRestart}
                                  />
                              );

                            case "se-intro":
                              return (
                                <SEIntroSlide
                                  onNext={() => setCurrentSlide(currentSlide + 1)}
                                />
                              );

                            case "se-fill-blank":
                              return (
                                  <SEFillBlankSlide
                                    question={currentSlideData.question}
                                    correctAnswer={currentSlideData.correctAnswer}
                                    onSubmit={(isCorrect) => handleSlideSubmit(1)}
                                  />
                              );


                            case "se-quiz":
                              return (
                                <SEQuizSlide
                                  question={currentSlideData.question}
                                  options={currentSlideData.options}
                                  correctAnswer={currentSlideData.correctAnswer}
                                  onSubmit={(isCorrect) => handleSlideSubmit(isCorrect)}
                                />
                              );

                            case "se-result":
                              return (
                                <SEResultScreen
                                  score={score}
                                  total={activeModule.slideFlow.length-1}
                                  onRestart={handleRestart}
                                  onNext={handleRestart}
                                />
                              );

                            // PASSWORD SECURITY MODULE CASES
                            case "password-intro":
                              return (
                                <PasswordIntroSlide
                                onNext={() => setCurrentSlide(currentSlide + 1)}
                                />
                              );

                            case "password-quiz":
                              return (
                                <PasswordQuizSlide
                                  question={currentSlideData.question}
                                  options={currentSlideData.options}
                                  correctAnswer={currentSlideData.correctAnswer}
                                  onSubmit={(isCorrect) => handleSlideSubmit(isCorrect)}
                                />
                              );

                            case "password-fillblank":
                              return (
                                <PasswordFillBlankSlide
                                  question={currentSlideData.question}
                                  correctAnswer={currentSlideData.correctAnswer}
                                  onSubmit={(isCorrect) => handleSlideSubmit(isCorrect)}
                                />
                              );

                            case "password-scenario":
                              return (
                                <PasswordScenarioSlide
                                  onSubmit={(isCorrect) => handleSlideSubmit(isCorrect)}
                                />
                              );

                            case "password-result":
                              return (
                                <PasswordResultScreen
                                  score={score}
                                  total={activeModule.slideFlow.length - 1}
                                  onRestart={handleRestart}
                                />
                              );


                          default:
     
                           return <p className="text-gray-400">Unknown slide type.</p>;
                        }
                    })()
                )}  
               </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default TrainingModules;