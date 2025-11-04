// File: src/components/user/trainingmodcomponents/ResultScreen.jsx
import React from "react";

const ResultScreen = ({ score, total, onReviewMistakes, onNextModule }) => {
  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-900 text-white p-6">
      {/* Header section */}
      <div className="w-full max-w-3xl text-center mb-8">
        <h1 className="text-3xl font-bold text-blue-400 mb-4">
          ?? Congratulations!
        </h1>
        <h2 className="text-2xl font-semibold mb-2">
          You completed the <span className="text-yellow-400">Phishing Awareness</span> module!
        </h2>
        <p className="text-lg text-gray-300 mt-3">
          You correctly answered{" "}
          <span className="font-bold text-green-400">{score}</span> out of{" "}
          <span className="font-bold">{total}</span> slides.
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
              style={{ width: `${(score / total) * 100}%` }}
            ></div>
          </div>
          <p className="text-gray-400 mt-2 text-sm">
            {(score / total) * 100 >= 80
              ? "Excellent job!"
              : (score / total) * 100 >= 50
              ? "Good effort — review areas to improve."
              : "Keep practicing! You can do better next time."}
          </p>
        </div>

        {/* Action buttons */}
        <div className="flex flex-col sm:flex-row justify-center gap-4 mt-8">
          <button
            onClick={onReviewMistakes}
            className="bg-yellow-500 hover:bg-yellow-600 text-gray-900 font-semibold py-2 px-6 rounded-lg transition-colors duration-300"
          >
            Review Mistakes
          </button>

          <button
            onClick={onNextModule}
            className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-6 rounded-lg transition-colors duration-300"
          >
            Continue to Next Module ?
          </button>
        </div>
      </div>
    </div>
  );
};

export default ResultScreen;