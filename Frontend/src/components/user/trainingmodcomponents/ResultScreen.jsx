// File: src/components/user/trainingmodcomponents/ResultScreen.jsx
import React from "react";

const ResultScreen = ({ message, score, total, onRetry, onNextModule }) => {
  const percentage = total > 0 ? Math.round((score / total) * 100) : 0;

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-900 text-white p-6">
      {/* Header section */}
      <div className="w-full max-w-3xl text-center mb-8">
        <h1 className="text-3xl font-bold text-blue-400 mb-4">
          Congratulations!
        </h1>

        {/* Custom message from props */}
        {message && (
          <h2 className="text-2xl font-semibold mb-2 text-yellow-400">
            {message}
          </h2>
        )}

        {/* Dynamic score display */}
        <p className="text-lg text-gray-300 mt-3">
          You correctly answered{" "}
          <span className="font-semibold text-green-400">{score}</span> out of{" "}
          <span className="font-semibold text-blue-400">{total}</span> slides.
        </p>
      </div>

      {/* Results summary */}
      <div className="bg-[#1a1a1a] rounded-lg shadow-xl p-8 w-full max-w-md text-center">
        {/* Progress visualization */}
        <div className="mb-6">
          <div className="text-sm text-gray-400 mb-2">Your Performance</div>
          <div className="w-full bg-gray-700 h-3 rounded-full overflow-hidden">
            <div
              className="bg-green-500 h-full transition-all duration-500"
              style={{ width: `${percentage}%` }}
            ></div>
          </div>
          <p className="text-gray-400 mt-2 text-sm">
            {percentage >= 80
              ? "Excellent job!"
              : percentage >= 50
              ? "Good effort. Review areas to improve."
              : "Keep practicing! You can do better next time."}
          </p>
        </div>

        {/* Action buttons */}
        <div className="flex flex-col sm:flex-row justify-center gap-4 mt-8">
          <button
            onClick={onRetry}
            className="bg-yellow-500 hover:bg-yellow-600 text-gray-900 font-semibold py-2 px-6 rounded-lg transition-colors duration-300"
          >
            Retry
          </button>

          <button
            onClick={onNextModule}
            className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-6 rounded-lg transition-colors duration-300"
          >
            Continue to Next Module
          </button>
        </div>
      </div>
    </div>
  );
};

export default ResultScreen;