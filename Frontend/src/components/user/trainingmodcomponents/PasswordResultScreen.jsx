import React from "react";

const PasswordResultScreen = ({ score, total, onRestart }) => {
  const percentage = Math.round((score / total) * 100);

  return (
    <div className="bg-[#1a1a1a] text-white p-8 rounded-lg shadow-lg text-center">
      <h2 className="text-3xl font-bold mb-4">Module Completed</h2>
      <p className="text-gray-300 mb-6">
        You got <span className="text-blue-400 font-semibold">{score}</span> out of{" "}
        <span className="text-blue-400 font-semibold">{total}</span> correct.
      </p>
      <p className="text-lg mb-6">
        {percentage === 100
          ? "Excellent work! You’ve mastered password security."
          : "Good effort! Review your mistakes and try again to strengthen your understanding."}
      </p>
      <button
        onClick={onRestart}
        className="bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-lg font-semibold"
      >
        Restart Module
      </button>
    </div>
  );
};

export default PasswordResultScreen;