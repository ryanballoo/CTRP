import React, { useState } from "react";

const PasswordFillBlankSlide = ({ question, correctAnswer, onSubmit }) => {
  const [answer, setAnswer] = useState("");
  const [feedback, setFeedback] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    const isCorrect =
      answer.trim().toLowerCase() === (correctAnswer || "").trim().toLowerCase();

    setFeedback(
      isCorrect
        ? "Correct! Symbols increase password complexity."
        : "Incorrect — strong passwords use letters, numbers, and symbols."
    );

    setTimeout(() => onSubmit(isCorrect), 1500);
  };

  return (
    <div className="bg-[#1a1a1a] text-white p-8 rounded-lg shadow-lg text-center">
      <h2 className="text-2xl font-semibold mb-4">{question}</h2>
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          value={answer}
          onChange={(e) => setAnswer(e.target.value)}
          placeholder="Type your answer..."
          className="px-4 py-2 border border-gray-600 bg-gray-800 rounded-md text-center"
        />
        <button
          type="submit"
          className="ml-4 bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded-md"
        >
          Submit
        </button>
      </form>
      {feedback && <p className="mt-4 text-lg">{feedback}</p>}
    </div>
  );
};

export default PasswordFillBlankSlide;