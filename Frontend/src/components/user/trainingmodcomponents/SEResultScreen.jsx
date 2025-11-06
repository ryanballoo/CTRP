// Frontend/src/components/user/trainingmodcomponents/SEResultScreen.jsx
import React from "react";

const SEResultScreen = ({ score, total, onRestart, onNext }) => {
  const passed = score / total >= 0.7;

  return (
    <div className="bg-[#1a1a1a] text-white rounded-lg p-8 text-center">
      <h2 className="text-3xl font-bold mb-4">Module Complete!</h2>
      <p className="text-lg mb-4">
        You scored <span className="text-blue-400 font-semibold">{score}</span> out of{" "}
        <span className="text-blue-400 font-semibold">{total}</span>
      </p>
      <p className="text-gray-400 mb-6">
        {passed
          ? "Excellent work! You’ve got a strong understanding of social engineering tactics."
          : "Review the material and try again to improve your awareness."}
      </p>

      <div className="flex justify-center space-x-4">
        <button
          onClick={onRestart}
          className="bg-gray-600 hover:bg-gray-700 px-6 py-2 rounded-lg transition-colors"
        >
          Retry Quiz
        </button>
        <button
          onClick={onNext}
          className="bg-green-600 hover:bg-green-700 px-6 py-2 rounded-lg transition-colors"
        >
          Continue to Next Module
        </button>
      </div>
    </div>
  );
};

export default SEResultScreen;