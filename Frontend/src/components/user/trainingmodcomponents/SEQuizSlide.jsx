// Frontend/src/components/user/trainingmodcomponents/SEQuizSlide.jsx
import React, { useState } from "react";

const SEQuizSlide = ({ question, options, correctAnswer, onSubmit }) => {
  const [selected, setSelected] = useState(null);
  const [feedback, setFeedback] = useState("");

  const handleSubmit = () => {
    const isCorrect = selected === correctAnswer;
    setFeedback(isCorrect ? "Correct!" : "Incorrect");
    setTimeout(() => onSubmit(isCorrect), 1200);
  };

  return (
    <div className="bg-[#1a1a1a] text-white rounded-lg p-8">
      <h2 className="text-2xl font-bold mb-6">{question}</h2>
      <div className="space-y-3 mb-6">
        {options.map((opt, i) => (
          <button
            key={i}
            onClick={() => setSelected(i)}
            className={`block w-full text-left px-4 py-3 rounded-lg border 
              transition-colors ${
                selected === i
                  ? "bg-blue-700 border-blue-500"
                  : "bg-[#2a2a2a] hover:bg-[#333333] border-gray-600"
              }`}
          >
            {opt}
          </button>
        ))}
      </div>
      <button
        onClick={handleSubmit}
        disabled={selected === null}
        className={`px-6 py-2 rounded-lg font-semibold ${
          selected === null
            ? "bg-gray-600 cursor-not-allowed"
            : "bg-green-600 hover:bg-green-700"
        }`}
      >
        Submit
      </button>
      {feedback && <p className="mt-4 text-lg">{feedback}</p>}
    </div>
  );
};

export default SEQuizSlide;