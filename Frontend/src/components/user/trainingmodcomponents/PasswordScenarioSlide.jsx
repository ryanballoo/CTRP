import React, { useState } from "react";

const PasswordScenarioSlide = ({ onSubmit }) => {
  const [choice, setChoice] = useState("");
  const [feedback, setFeedback] = useState("");

  const handleSelect = (option) => {
    setChoice(option);
    const isCorrect = option === "Use a unique password for each site";
    setFeedback(
      isCorrect
        ? "Correct! Reusing passwords increases risk if one account is breached."
        : "Not safe — reusing passwords makes all your accounts vulnerable."
    );
    setTimeout(() => onSubmit(isCorrect), 1500);
  };

  return (
    <div className="bg-[#1a1a1a] text-white p-8 rounded-lg shadow-lg">
      <h2 className="text-2xl font-bold mb-6">Scenario:</h2>
      <p className="mb-6 text-gray-300">
        You use the same password for your email, social media, and banking apps. 
        One of these gets hacked. What’s the best action?
      </p>
      <div className="space-y-4">
        {[
          "Keep using the same password but add symbols",
          "Use a unique password for each site",
          "Write passwords on a sticky note"
        ].map((option, idx) => (
          <button
            key={idx}
            onClick={() => handleSelect(option)}
            className={`block w-full text-left p-4 rounded-md ${
              choice === option ? "bg-blue-700" : "bg-[#222]"
            }`}
          >
            {option}
          </button>
        ))}
      </div>
      {feedback && <p className="mt-6 text-lg">{feedback}</p>}
    </div>
  );
};

export default PasswordScenarioSlide;