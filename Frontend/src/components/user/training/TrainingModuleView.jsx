import React, { useState, useEffect } from 'react';
import { trainingAPI } from '../../../services/trainingAPI';
import { quizService } from '../../../services/quizService';

const TrainingModuleView = ({ module, onBack, onQuizComplete }) => {

  const [activeTab, setActiveTab] = useState('overview');
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState({});
  const [quizCompleted, setQuizCompleted] = useState(false);
  const [quizScore, setQuizScore] = useState(0);
  const [completedLessons, setCompletedLessons] = useState([]);
  const [moduleProgress, setModuleProgress] = useState({});

  // Load progress on component mount
  useEffect(() => {
    if (module) {
      loadProgress();
    }
  }, [module]);

  const loadProgress = async () => {
    try {
      const response = await trainingAPI.getUserProgress(module.id);
      const progress = response.progress;
      setCompletedLessons(progress.completedLessons || []);
      
      if (progress.quizResult) {
        setQuizCompleted(true);
        setQuizScore(progress.quizResult.score);
      }
    } catch (error) {
      console.error('Failed to load progress:', error);
    }
  };

  // Mark lesson as completed
  const markLessonComplete = async (lessonId) => {
    if (!completedLessons.includes(lessonId)) {
      try {
        await trainingAPI.markLessonComplete(module.id, lessonId);
        setCompletedLessons([...completedLessons, lessonId]);
        console.log(`✅ Lesson ${lessonId} marked as complete`);
      } catch (error) {
        console.error('Failed to mark lesson complete:', error);
      }
    }
  };

  const handleQuizSubmit = async () => {
    let score = 0;
    const questions = module.quiz?.questions || [];
    
    questions.forEach((question, index) => {
      if (selectedAnswers[index] === question.correctAnswer) {
        score++;
      }
    });
    
    setQuizScore(score);
    setQuizCompleted(true);
    
    console.log(`✅ Quiz completed: ${score}/${questions.length}`);
    
    // Submit quiz result to API
    try {
      const quizData = {
        quizId: `quiz-${module.id}`,
        moduleId: module.id,
        score: score,
        totalQuestions: questions.length,
        completionTime: 0, // You can track this if needed
        answers: Object.entries(selectedAnswers).map(([questionIndex, answerIndex]) => ({
          questionId: parseInt(questionIndex) + 1,
          selectedAnswer: answerIndex,
          correctAnswer: questions[parseInt(questionIndex)]?.correctAnswer
        }))
      };
      
      const result = await quizService.submitQuizResult(quizData);
      console.log('✅ Quiz result submitted to API:', result);
      
      // Call parent callback if provided
      if (onQuizComplete) {
        onQuizComplete(score, questions.length);
      }
    } catch (error) {
      console.error('❌ Failed to submit quiz result:', error);
    }
  };

  const renderOverview = () => (
    <div className="bg-[#1a1a1a] rounded-lg p-8">
      <h2 className="text-3xl font-bold text-white mb-6">{module.title}</h2>
      <p className="text-gray-300 text-lg mb-8 leading-relaxed">{module.description}</p>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-[#2a2a2a] rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-2">Duration</h3>
          <p className="text-blue-400 text-2xl font-bold">{module.estimatedTime} min</p>
        </div>
        <div className="bg-[#2a2a2a] rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-2">Difficulty</h3>
          <p className="text-green-400 text-2xl font-bold">{module.difficulty}</p>
        </div>
        <div className="bg-[#2a2a2a] rounded-lg p-6">
          <h3 className="text-lg font-semibold text-white mb-2">Lessons</h3>
          <p className="text-purple-400 text-2xl font-bold">{module.lessons?.length || 0}</p>
        </div>
      </div>

      {/* Progress Overview */}
      <div className="bg-[#2a2a2a] rounded-lg p-6 mb-6">
        <h3 className="text-xl font-semibold text-white mb-4">Your Progress</h3>
        <div className="flex items-center justify-between mb-2">
          <span className="text-gray-300">Lessons Completed</span>
          <span className="text-blue-400 font-semibold">
            {completedLessons.length}/{module.lessons?.length || 0}
          </span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2 mb-4">
          <div 
            className="bg-blue-600 h-2 rounded-full transition-all duration-300"
            style={{ 
              width: `${module.lessons?.length ? (completedLessons.length / module.lessons.length) * 100 : 0}%` 
            }}
          ></div>
        </div>
        {quizCompleted && (
          <div className="text-green-400 font-semibold">
            ✅ Interactive Quiz Completed: {quizScore}/{module.quiz?.questions?.length || 0}
          </div>
        )}
      </div>

      <div className="bg-[#2a2a2a] rounded-lg p-6">
        <h3 className="text-xl font-semibold text-white mb-4">What You'll Learn</h3>
        <ul className="text-gray-300 space-y-2">
          {module.lessons?.map((lesson, index) => (
            <li key={index} className="flex items-center">
              <span className={`w-2 h-2 rounded-full mr-3 ${
                completedLessons.includes(lesson.id) ? 'bg-green-400' : 'bg-blue-400'
              }`}></span>
              <span className={completedLessons.includes(lesson.id) ? 'line-through text-gray-500' : ''}>
                {lesson.title}
              </span>
              {completedLessons.includes(lesson.id) && (
                <span className="ml-2 text-green-400">✓</span>
              )}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );

  const renderLessons = () => (
    <div className="bg-[#1a1a1a] rounded-lg p-8">
      <h2 className="text-2xl font-bold text-white mb-6">Lessons</h2>
      <div className="space-y-6">
        {module.lessons?.map((lesson, index) => (
          <div key={index} className="bg-[#2a2a2a] rounded-lg p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xl font-semibold text-white flex items-center">
                {completedLessons.includes(lesson.id) && (
                  <span className="text-green-400 mr-2">✓</span>
                )}
                {lesson.title}
              </h3>
              <div className="flex items-center space-x-3">
                <span className="text-sm text-gray-400">{lesson.duration} min</span>
                {!completedLessons.includes(lesson.id) && (
                  <button
                    onClick={() => markLessonComplete(lesson.id)}
                    className="bg-blue-600 hover:bg-blue-700 text-white px-3 py-1 rounded text-sm"
                  >
                    Mark Complete
                  </button>
                )}
              </div>
            </div>
            <p className={`leading-relaxed ${
              completedLessons.includes(lesson.id) ? 'text-gray-500' : 'text-gray-300'
            }`}>
              {lesson.content}
            </p>
          </div>
        ))}
      </div>
    </div>
  );

  const renderQuiz = () => {
    const questions = module.quiz?.questions || [];
    
    if (quizCompleted) {
      return (
        <div className="bg-[#1a1a1a] rounded-lg p-8 text-center">
          <h2 className="text-3xl font-bold text-white mb-6">Interactive Quiz Complete!</h2>
          <div className="bg-[#2a2a2a] rounded-lg p-8 mb-6">
            <p className="text-6xl font-bold text-blue-400 mb-4">{quizScore}/{questions.length}</p>
            <p className="text-xl text-gray-300">
              You scored {Math.round((quizScore / questions.length) * 100)}%
            </p>
            <p className="text-sm text-gray-400 mt-2">
              {quizScore >= Math.ceil(questions.length * 0.7) ? 
                '🎉 Congratulations! You passed!' : 
                '📚 Keep studying and try again!'
              }
            </p>
          </div>
          <button
            onClick={() => {
              setQuizCompleted(false);
              setCurrentQuestionIndex(0);
              setSelectedAnswers({});
              setQuizScore(0);
            }}
            className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-semibold"
          >
            Retake Interactive Quiz
          </button>
        </div>
      );
    }

    if (questions.length === 0) {
      return (
        <div className="bg-[#1a1a1a] rounded-lg p-8 text-center">
          <h2 className="text-2xl font-bold text-white mb-4">No Interactive Quiz Available</h2>
          <p className="text-gray-300">This module doesn't have an interactive quiz yet.</p>
        </div>
      );
    }

    const currentQuestion = questions[currentQuestionIndex];

    return (
      <div className="bg-[#1a1a1a] rounded-lg p-8">
        <div className="mb-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-2xl font-bold text-white">Interactive Quiz</h2>
            <span className="text-gray-400">
              Question {currentQuestionIndex + 1} of {questions.length}
            </span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-2">
            <div 
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${((currentQuestionIndex + 1) / questions.length) * 100}%` }}
            ></div>
          </div>
        </div>

        <div className="bg-[#2a2a2a] rounded-lg p-6 mb-6">
          <h3 className="text-xl font-semibold text-white mb-6">{currentQuestion.question}</h3>
          <div className="space-y-3">
            {currentQuestion.options?.map((option, optionIndex) => (
              <label key={optionIndex} className="flex items-center p-3 bg-[#3a3a3a] rounded-lg cursor-pointer hover:bg-[#4a4a4a] transition-colors">
                <input
                  type="radio"
                  name={`question-${currentQuestionIndex}`}
                  value={optionIndex}
                  checked={selectedAnswers[currentQuestionIndex] === optionIndex}
                  onChange={(e) => setSelectedAnswers({
                    ...selectedAnswers,
                    [currentQuestionIndex]: parseInt(e.target.value)
                  })}
                  className="mr-3"
                />
                <span className="text-gray-300">{option}</span>
              </label>
            ))}
          </div>
        </div>

        <div className="flex justify-between">
          <button
            onClick={() => setCurrentQuestionIndex(Math.max(0, currentQuestionIndex - 1))}
            disabled={currentQuestionIndex === 0}
            className="bg-gray-600 hover:bg-gray-700 disabled:bg-gray-800 disabled:cursor-not-allowed text-white px-6 py-3 rounded-lg font-semibold"
          >
            Previous
          </button>
          
          {currentQuestionIndex === questions.length - 1 ? (
            <button
              onClick={handleQuizSubmit}
              disabled={selectedAnswers[currentQuestionIndex] === undefined}
              className="bg-green-600 hover:bg-green-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white px-6 py-3 rounded-lg font-semibold"
            >
              Submit Interactive Quiz
            </button>
          ) : (
            <button
              onClick={() => setCurrentQuestionIndex(Math.min(questions.length - 1, currentQuestionIndex + 1))}
              disabled={selectedAnswers[currentQuestionIndex] === undefined}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white px-6 py-3 rounded-lg font-semibold"
            >
              Next
            </button>
          )}
        </div>
      </div>
    );
  };

  return (
    <div className="max-w-6xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <button
          onClick={onBack}
          className="bg-gray-700 hover:bg-gray-600 text-white px-4 py-2 rounded-lg flex items-center"
        >
          ← Back to Modules
        </button>
      </div>

      {/* Tabs */}
      <div className="flex space-x-1 mb-8 bg-[#2a2a2a] rounded-lg p-1">
        {['overview', 'lessons', 'quiz'].map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-colors ${
              activeTab === tab
                ? 'bg-blue-600 text-white'
                : 'text-gray-400 hover:text-white hover:bg-[#3a3a3a]'
            }`}
          >
            {tab === 'quiz' ? 'Interactive Quiz' : tab.charAt(0).toUpperCase() + tab.slice(1)}
          </button>
        ))}
      </div>

      {/* Content */}
      {activeTab === 'overview' && renderOverview()}
      {activeTab === 'lessons' && renderLessons()}
      {activeTab === 'quiz' && renderQuiz()}
    </div>
  );
};

export default TrainingModuleView;