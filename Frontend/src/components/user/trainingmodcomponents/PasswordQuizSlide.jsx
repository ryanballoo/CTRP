import React, { useState } from "react";

const PasswordQuizSlide = ({ question, options, correctAnswer, onSubmit }) => {
  const [selected, setSelected] = useState("");
  const [feedback, setFeedback] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    const isCorrect = selected === options[correctAnswer];
    setFeedback(
      isCorrect
        ? "Correct! Strong passwords are unpredictable and complex."
        : "Not quite right...think about what makes a password harder to guess."
    );
    setTimeout(() => onSubmit(isCorrect), 1500);
  };

  return (
    <div className="bg-[#1a1a1a] text-white p-8 rounded-lg shadow-lg">
      <h2 className="text-2xl font-bold mb-6">{question}</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        {options.map((opt, index) => (
          <label
            key={index}
            className={`block p-3 border rounded-lg cursor-pointer ${
              selected === opt ? "bg-blue-600 border-blue-400" : "bg-[#222] border-gray-600"
            }`}
          >
            <input
              type="radio"
              name="option"
              value={opt}
              checked={selected === opt}
              onChange={() => setSelected(opt)}
              className="mr-3"
            />
            {opt}
          </label>
        ))}
        <button
          type="submit"
          className="mt-4 bg-blue-600 hover:bg-blue-700 px-6 py-2 rounded-lg"
        >
          Submit
        </button>
      </form>
      {feedback && <p className="mt-4 text-lg">{feedback}</p>}
    </div>
  );
};

export default PasswordQuizSlide;