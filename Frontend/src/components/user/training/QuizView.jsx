// Frontend/src/components/user/training/QuizView.jsx
import React, { useState, useEffect } from "react";
import ProgressBar from "./ProgressBar";

/**
 * Enhanced quiz view component for training modules
 * Handles quiz navigation, answer selection, scoring, and results display
 * 
 * @param {Object} quiz - Quiz data object with questions
 * @param {Object} progress - User progress data including existing quiz results
 * @param {Function} onSubmit - Handler for quiz submission
 * @param {Object} colorTheme - Color theme object
 * @param {boolean} allowRetake - Whether user can retake the quiz
 * @param {number} passingScore - Minimum score to pass (default: 70)
 */
const QuizView = ({ 
  quiz, 
  progress = {}, 
  onSubmit, 
  colorTheme,
  allowRetake = true,
  passingScore = 70
}) => {
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [showResults, setShowResults] = useState(false);
  const [timeSpent, setTimeSpent] = useState(0);
  const [startTime] = useState(Date.now());

  // Initialize component state
  useEffect(() => {
    // Show results if quiz was already completed
    if (progress.quizScore !== null && progress.quizScore !== undefined) {
      setShowResults(true);
      if (progress.quizAnswers) {
        setAnswers(progress.quizAnswers);
      }
    }
  }, [progress]);

  // Track time spent on quiz
  useEffect(() => {
    const interval = setInterval(() => {
      setTimeSpent(Math.floor((Date.now() - startTime) / 1000));
    }, 1000);

    return () => clearInterval(interval);
  }, [startTime]);

  if (!quiz || !quiz.questions || quiz.questions.length === 0) {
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
              d="M8.228 9c.549-1.165 2.03-2 3.772-2 2.21 0 4 1.343 4 3 0 1.4-1.278 2.575-3.006 2.907-.542.104-.994.54-.994 1.093m0 3h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" 
            />
          </svg>
        </div>
        <h3 className="text-xl font-semibold text-white mb-2">No Interactive Quiz Available</h3>
        <p className="text-gray-400">This module doesn't have an interactive quiz yet.</p>
      </div>
    );
  }

  const handleAnswerSelect = (questionId, selectedOption) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: selectedOption
    }));
  };

  const handleSubmitQuiz = () => {
    let correctAnswers = 0;
    quiz.questions.forEach(question => {
      if (answers[question.id] === question.correctAnswer) {
        correctAnswers++;
      }
    });

    const finalScore = Math.round((correctAnswers / quiz.questions.length) * 100);
    const quizResults = { 
      score: finalScore, 
      answers,
      timeSpent,
      correctAnswers,
      totalQuestions: quiz.questions.length
    };

    onSubmit(quizResults);
    setShowResults(true);
  };

  const resetQuiz = () => {
    setCurrentQuestionIndex(0);
    setAnswers({});
    setShowResults(false);
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getScoreColor = (score) => {
    if (score >= 90) return 'text-green-400';
    if (score >= passingScore) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getScoreMessage = (score) => {
    if (score >= 90) return 'Outstanding performance! 🎉';
    if (score >= passingScore) return 'Great job! You passed! ✅';
    return 'Keep studying and try again! 📚';
  };

  // Results view
  if (showResults) {
    const score = progress.quizScore || 0;
    const isPassing = score >= passingScore;

    return (
      <div className="max-w-4xl mx-auto">
        <div className="text-center mb-8">
          <h2 className="text-3xl font-bold text-white mb-4">Interactive Quiz Results</h2>
          
          {/* Score Display */}
          <div className={`${colorTheme.bg} rounded-xl p-8 mb-6`}>
            <div className={`text-7xl font-bold mb-4 ${getScoreColor(score)}`}>
              {score}%
            </div>
            <p className={`${colorTheme.text} text-xl mb-4`}>
              {getScoreMessage(score)}
            </p>
            <div className={`${colorTheme.text} opacity-75 space-y-1`}>
              <p>Correct Answers: {progress.correctAnswers || 0} / {quiz.questions.length}</p>
              {progress.timeSpent && (
                <p>Time Spent: {formatTime(progress.timeSpent)}</p>
              )}
            </div>
          </div>

          {/* Performance Badge */}
          <div className="flex justify-center mb-6">
            <div className={`
              inline-flex items-center px-6 py-3 rounded-full text-lg font-semibold
              ${isPassing 
                ? 'bg-green-900/30 text-green-400 border border-green-500' 
                : 'bg-red-900/30 text-red-400 border border-red-500'
              }
            `}>
              {isPassing ? (
                <>
                  <svg className="w-6 h-6 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                  </svg>
                  Passed
                </>
              ) : (
                <>
                  <svg className="w-6 h-6 mr-2" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                  </svg>
                  Not Passed
                </>
              )}
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex justify-center space-x-4">
            {allowRetake && !isPassing && (
              <button
                onClick={resetQuiz}
                className={`
                  px-6 py-3 rounded-lg font-semibold transition-colors
                  ${colorTheme.bg} ${colorTheme.hover} ${colorTheme.text}
                  focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 focus:ring-white
                `}
              >
                Retake Interactive Quiz
              </button>
            )}
          </div>
        </div>

        {/* Answer Review */}
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-xl font-semibold text-white mb-6">Answer Review</h3>
          <div className="space-y-6">
            {quiz.questions.map((question, index) => {
              const userAnswer = answers[question.id];
              const isCorrect = userAnswer === question.correctAnswer;
              
              return (
                <div key={question.id} className="border-b border-gray-700 pb-4 last:border-b-0">
                  <div className="flex items-start space-x-3 mb-3">
                    <div className={`
                      w-6 h-6 rounded-full flex items-center justify-center text-sm font-semibold
                      ${isCorrect ? 'bg-green-500 text-white' : 'bg-red-500 text-white'}
                    `}>
                      {index + 1}
                    </div>
                    <div className="flex-1">
                      <h4 className="text-white font-medium mb-2">{question.question}</h4>
                      <div className="space-y-2">
                        {question.options.map((option, optionIndex) => {
                          const isUserChoice = userAnswer === optionIndex;
                          const isCorrectChoice = question.correctAnswer === optionIndex;
                          
                          return (
                            <div
                              key={optionIndex}
                              className={`
                                p-3 rounded-lg border transition-colors
                                ${isCorrectChoice 
                                  ? 'bg-green-900/20 border-green-500 text-green-300'
                                  : isUserChoice && !isCorrect
                                    ? 'bg-red-900/20 border-red-500 text-red-300'
                                    : 'bg-gray-700 border-gray-600 text-gray-300'
                                }
                              `}
                            >
                              <div className="flex items-center space-x-2">
                                <span>{option}</span>
                                {isCorrectChoice && (
                                  <span className="text-green-400 text-sm">(Correct)</span>
                                )}
                                {isUserChoice && !isCorrect && (
                                  <span className="text-red-400 text-sm">(Your answer)</span>
                                )}
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    );
  }

  // Quiz taking view
  const currentQuestion = quiz.questions[currentQuestionIndex];
  const answeredQuestions = Object.keys(answers).length;
  const progressPercent = (answeredQuestions / quiz.questions.length) * 100;
  const canSubmit = answeredQuestions === quiz.questions.length;

  return (
    <div className="max-w-4xl mx-auto">
      {/* Quiz Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h2 className="text-2xl font-bold text-white mb-2">Interactive Quiz</h2>
          <p className="text-gray-400">
            Complete all questions to finish the module
          </p>
        </div>
        <div className="text-right">
          <div className="text-sm text-gray-400 mb-1">Time Elapsed</div>
          <div className="text-lg font-mono text-white">{formatTime(timeSpent)}</div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mb-8">
        <ProgressBar
          progress={progressPercent}
          current={answeredQuestions}
          total={quiz.questions.length}
          label="questions"
          colorTheme={colorTheme}
          size="md"
          showPercentage={true}
        />
      </div>

      {/* Question */}
      <div className="bg-gray-800 rounded-lg p-8 mb-8">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-semibold text-white">
            Question {currentQuestionIndex + 1} of {quiz.questions.length}
          </h3>
          <div className="text-sm text-gray-400">
            {answers[currentQuestion.id] !== undefined ? 'Answered' : 'Not answered'}
          </div>
        </div>

        <h4 className="text-lg text-white mb-6 leading-relaxed">
          {currentQuestion.question}
        </h4>

        <div className="space-y-3">
          {currentQuestion.options.map((option, index) => (
            <button
              key={index}
              onClick={() => handleAnswerSelect(currentQuestion.id, index)}
              className={`
                w-full text-left p-4 rounded-lg border transition-all duration-200
                ${answers[currentQuestion.id] === index
                  ? `${colorTheme.bg} border-transparent ${colorTheme.text} shadow-lg`
                  : 'bg-gray-700 border-gray-600 text-gray-300 hover:bg-gray-600 hover:border-gray-500'
                }
                focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-800 focus:ring-white
              `}
              aria-pressed={answers[currentQuestion.id] === index}
            >
              <div className="flex items-center space-x-3">
                <div className={`
                  w-5 h-5 rounded-full border-2 flex items-center justify-center
                  ${answers[currentQuestion.id] === index
                    ? `border-transparent ${colorTheme.text}`
                    : 'border-gray-500'
                  }
                `}>
                  {answers[currentQuestion.id] === index && (
                    <div className="w-2 h-2 rounded-full bg-current" />
                  )}
                </div>
                <span className="flex-1">{option}</span>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Navigation */}
      <div className="flex items-center justify-between">
        <button
          onClick={() => setCurrentQuestionIndex(Math.max(0, currentQuestionIndex - 1))}
          disabled={currentQuestionIndex === 0}
          className={`
            flex items-center space-x-2 px-6 py-3 rounded-lg font-medium transition-colors
            ${currentQuestionIndex === 0
              ? 'bg-gray-700 text-gray-400 cursor-not-allowed' 
              : 'bg-gray-700 text-white hover:bg-gray-600 focus:outline-none focus:ring-2 focus:ring-gray-500'
            }
          `}
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
          <span>Previous</span>
        </button>

        <div className="flex items-center space-x-4">
          {/* Question indicators */}
          <div className="flex space-x-1">
            {quiz.questions.map((_, index) => (
              <button
                key={index}
                onClick={() => setCurrentQuestionIndex(index)}
                className={`
                  w-8 h-8 rounded-full text-sm font-medium transition-colors
                  ${index === currentQuestionIndex
                    ? `${colorTheme.bg} ${colorTheme.text}`
                    : answers[quiz.questions[index].id] !== undefined
                      ? 'bg-green-500 text-white'
                      : 'bg-gray-600 text-gray-300 hover:bg-gray-500'
                  }
                  focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 focus:ring-white
                `}
                aria-label={`Go to question ${index + 1}`}
              >
                {index + 1}
              </button>
            ))}
          </div>

          {currentQuestionIndex === quiz.questions.length - 1 ? (
            <button
              onClick={handleSubmitQuiz}
              disabled={!canSubmit}
              className={`
                flex items-center space-x-2 px-8 py-3 rounded-lg font-semibold transition-colors
                ${!canSubmit
                  ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                  : `${colorTheme.bg} ${colorTheme.hover} ${colorTheme.text} focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 focus:ring-white`
                }
              `}
            >
              <span>Submit Interactive Quiz</span>
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </button>
          ) : (
            <button
              onClick={() => setCurrentQuestionIndex(Math.min(quiz.questions.length - 1, currentQuestionIndex + 1))}
              className={`
                flex items-center space-x-2 px-6 py-3 rounded-lg font-semibold transition-colors
                ${colorTheme.bg} ${colorTheme.hover} ${colorTheme.text}
                focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 focus:ring-white
              `}
            >
              <span>Next</span>
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default QuizView;