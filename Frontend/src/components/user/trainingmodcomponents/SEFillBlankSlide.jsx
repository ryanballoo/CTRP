// Frontend/src/components/user/trainingmodcomponents/SEFillBlankSlide.jsx
import React, { useState } from "react";

const SEFillBlankSlide = ({ question, correctAnswer, onSubmit }) => {
  const [userAnswer, setUserAnswer] = useState("");
  const [feedback, setFeedback] = useState("");

  const handleSubmit = () => {
    const isCorrect = userAnswer.trim().toLowerCase() === (correctAnswer || "").trim().toLowerCase();
    setFeedback(isCorrect ? "Correct!" : "Try again...think human psychology.");

    /*give user 1.5 seconds to see feedback before moving to the next slide*/
    setTimeout(() => {
      onSubmit(isCorrect); 
    }, 1500);
  };

  return (
    <div className="bg-[#1a1a1a] text-white p-6 rounded-lg shadow-md">
      <h2 className="text-2xl font-semibold mb-4">{question}</h2>
      <input
        type="text"
        value={userAnswer}
        onChange={(e) => setUserAnswer(e.target.value)}
        placeholder="Type your answer here..."
        className="w-full p-2 rounded bg-gray-800 text-white mb-4"
      />
      <button
        onClick={handleSubmit}
        className="bg-purple-600 hover:bg-purple-700 px-4 py-2 rounded"
      >
        Submit
      </button>
      {feedback && <p className="mt-3 text-lg">{feedback}</p>}
    </div>
  );
};

export default SEFillBlankSlide;