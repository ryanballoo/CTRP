//File: Frontend/src/components/user/trainingmodcomponents/FillBlankSlide.jsx
import React, { useState } from "react";

const FillBlankSlide = ({ question, correctAnswer, onSubmit }) => {
	const [userAnswer, setUserAnswer] = useState("");
	const [feedback, setFeedback] = useState("");

	const handleSubmit = (e) => {
		e.preventDefault();
		console.log('🎯 FillBlankSlide handleSubmit called:', { userAnswer, correctAnswer });

		//normalize both strings for comparison (ignore case & space)
		const isCorrect = 
		  userAnswer.trim().toLowerCase() === (correctAnswer || "").trim().toLowerCase();

		if (isCorrect) {
			setFeedback("Correct! Phishing emails often create urgency to trick you. ");
		} else { setFeedback ("Not quite - phishing emails often create a sense of urgency."); }

		//give user 1.5 seconds to see feedback before moving to the next slide
        setTimeout(() => {
			console.log('🎯 FillBlankSlide calling onSubmit:', isCorrect);
			onSubmit(isCorrect); 
        }, 1500);

	};

	return (
		<div className="flex flex-col items-center justify-center min-h-[70vh] p-6 bg-[#1a1a1a] rounded-lg shadow-md">
		  <h2 className="text-xl font-semibold text-white mb-6 text-center">
		  {question}
		  </h2>

		  <form onSubmit={handleSubmit} className="flex flex-col items-center space-y-4">
		    <input
		    type="text"
			placeholder="Type your answer..."
			value={userAnswer}
			onChange={(e) => setUserAnswer(e.target.value)}
			className="border border-gray-600 bg-gray-800 text-white rounded-md px-4 py-2 focus: outline-none focus:ring-2 focus:ring-blue-400 w-64 text-center placeholder-gray-400"
		    />
		    <button
		    type="submit"
			className="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-6 py-2 rounded-md transition"
		    >
		      Submit 
		    </button>
		   </form>

		   {feedback && (
			  <p
			   className={`mt-6 text-lg font-medium ${
				   feedback.toLowerCase().includes("correct") ? "text-green-600" : "text-red-600"}`}
			  >
			  {feedback}
			  </p>
		    )}
	     </div>
	   );

};

export default FillBlankSlide;
