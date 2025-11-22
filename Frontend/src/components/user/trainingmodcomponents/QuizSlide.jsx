// File: src/components/user/trainingmodcomponents/QuizSlide.jsx
import React, { useState } from "react";

const QuizSlide = ({ question, options, correctAnswer, onSubmit }) => {
  const [selectedOption, setSelectedOption] = useState("");
  const [feedback, setFeedback] = useState("");

  console.log('🎯 QuizSlide props:', { question, options, correctAnswer });

  const handleSubmit = (e) => {
    e.preventDefault();
    console.log('🎯 QuizSlide handleSubmit called:', { selectedOption, correctAnswer });
    
    const isCorrect = selectedOption === options[correctAnswer];
    const answerIndex = options.indexOf(selectedOption);

    if (isCorrect) {
      setFeedback("Correct!");
    } else {
      setFeedback("Incorrect. Try again!");
    }

    /*give user 1.5 seconds to see feedback before moving to the next slide*/
    setTimeout(() => {
      console.log('🎯 QuizSlide calling onSubmit:', { isCorrect, answerIndex });
      onSubmit(isCorrect, answerIndex); 
    }, 2000);
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-[#111111] p-6">
      <h2 className="text-2xl font-semibold mb-6 text-white">
        {question || "Which of the following is a red flag for phishing?"}
      </h2>

      <form
        onSubmit={handleSubmit}
        className="bg-[#1a1a1a] p-6 rounded-lg shadow-lg w-full max-w-md"
      >
        <div className="flex flex-col gap-4 text-lg mb-6">
          {(options || ["Personalized greeting", "Urgent request for credentials", "Message from a known sender"]).map((option, index) => (
            <label key={index} className="flex items-center text-white">
              <input
                type="radio"
                name="quizOption"
                value={option}
                checked={selectedOption === option}
                onChange={(e) => setSelectedOption(e.target.value)}
                className="mr-3"
              />
              {option}
            </label>
          ))}
        </div>

        <button
          type="submit"
          className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded"
        >
          Submit
        </button>

        {feedback && (
          <p
            className={`mt-4 text-lg font-medium text-center ${
              feedback.startsWith("?")
                ? "text-green-600"
                : "text-red-600"
            }`}
          >
            {feedback}
          </p>
        )}
      </form>
    </div>
  );
};

export default QuizSlide;