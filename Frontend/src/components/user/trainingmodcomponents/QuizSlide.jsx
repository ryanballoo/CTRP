// File: src/components/user/trainingmodcomponents/QuizSlide.jsx
import React, { useState } from "react";

const QuizSlide = ({ onSubmit }) => {
  const [selectedOption, setSelectedOption] = useState("");
  const [feedback, setFeedback] = useState("");

  const correctAnswer = "Urgent request for credentials";

  const handleSubmit = (e) => {
    e.preventDefault();
    const isCorrect = selectedOption === correctAnswer;

    if (isCorrect) {
      setFeedback("Correct! Phishing emails often use urgency or requests for credentials.");
    } else {
      setFeedback("Incorrect. Think about what scammers ask you to do quickly or urgently.");
    }

    /*give user 1.5 seconds to see feedback before moving to the next slide*/
    setTimeout(() => {
    onSubmit(isCorrect); 
    }, 2000);
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50 p-6">
      <h2 className="text-2xl font-semibold mb-6 text-gray-800">
        Which of the following is a red flag for phishing?
      </h2>

      <form
        onSubmit={handleSubmit}
        className="bg-white p-6 rounded-lg shadow-lg w-full max-w-md"
      >
        <div className="flex flex-col gap-4 text-lg mb-6">
          <label className="flex items-center">
            <input
              type="radio"
              name="quizOption"
              value="Personalized greeting"
              checked={selectedOption == "Personalized greeting"}
              onChange={(e) => setSelectedOption(e.target.value)}
              className="mr-3"
            />
            Personalized greeting
          </label>

          <label className="flex items-center">
            <input
              type="radio"
              name="quizOption"
              value="Urgent request for credentials"
              checked={selectedOption == "Urgent request for credentials"}
              onChange={(e) => setSelectedOption(e.target.value)}
              className="mr-3"
            />
            Urgent request for credentials
          </label>

          <label className="flex items-center">
            <input
              type="radio"
              name="quizOption"
              value="Message from a known sender"
              checked={selectedOption == "Message from a known sender"}
              onChange={(e) => setSelectedOption(e.target.value)}
              className="mr-3"
            />
            Message from a known sender
          </label>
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