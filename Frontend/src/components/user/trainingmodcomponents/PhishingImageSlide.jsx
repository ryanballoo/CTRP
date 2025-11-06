// Changes for PhishingImageSlide.jsx to improve layout, button spacing, image size, and add zoom functionality

import React, { useState } from "react";
import nonphishing1 from "../../../assets/training-images/nonphishing1.png";
import nonphishing2 from "../../../assets/training-images/nonphishing2.png";
import nonphishing3 from "../../../assets/training-images/nonphishing3.png";
import phishing1 from "../../../assets/training-images/phishing1.png";
import phishing2 from "../../../assets/training-images/phishing2.png";
import phishing3 from "../../../assets/training-images/phishing3.png";
import phishing4 from "../../../assets/training-images/phishing4.png";

const PhishingImageSlide = ({ onSubmit, onNext, onBack, currentIndex, totalImages }) => {
  // Image data - 3 legitimate, 4 phishing (7 total)
  const images = [
    { id: 1, src: nonphishing1, type: "legitimate", explanation: "..." },
    { id: 2, src: nonphishing2, type: "legitimate", explanation: "..." },
    { id: 3, src: nonphishing3, type: "legitimate", explanation: "..." },
    { id: 4, src: phishing1, type: "phishing", explanation: "..." },
    { id: 5, src: phishing2, type: "phishing", explanation: "..." },
    { id: 6, src: phishing3, type: "phishing", explanation: "..." },
    { id: 7, src: phishing4, type: "phishing", explanation: "..." }
  ];

  const [selectedAnswer, setSelectedAnswer] = useState("");
  const [showHint, setShowHint] = useState(false);
  const [showFeedback, setShowFeedback] = useState(false);
  const [isCorrect, setIsCorrect] = useState(false);
  const [showZoom, setShowZoom] = useState(false); // New state for zoom modal

  const currentImage = images[currentIndex];

  const handleSubmit = () => {
    if (!selectedAnswer) return;
    const correct = selectedAnswer === currentImage.type;
    setIsCorrect(correct);
    setShowFeedback(true);

    if (onSubmit) onSubmit(correct);
  };

  const handleContinue = () => {
    setShowFeedback(false);
    setSelectedAnswer("");
    setShowHint(false);
    if (onNext) onNext();
  };

  const progressBars = '■'.repeat(currentIndex + 1) + '□'.repeat(totalImages - currentIndex - 1);

  return (
    <div className="min-h-screen bg-gray-900 text-white p-6">
      {/* Header */}
      <div className="max-w-5xl mx-auto"> {/* Increased max-w for better layout */}
        <div className="flex justify-between items-center mb-8">
          <div className="flex items-center space-x-3">
            <img src="/cybernest-logo.png" alt="CyberNest Logo" className="h-10 w-10" />
            <h1 className="text-xl font-semibold">CyberNest Academy</h1>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-400 mb-1">Progress</div>
            <div className="flex items-center space-x-3">
              <div className="text-sm font-mono bg-gray-800 px-2 py-1 rounded">
                [{progressBars}] {currentIndex + 1}/{totalImages}
              </div>
            </div>
          </div>
        </div>
        {/* Main Content */}
        <div className="bg-[#1a1a1a] rounded-lg p-8">
          {/* Slide Title */}
          <h2 className="text-2xl font-bold text-center mb-8">
            Is this email phishing or legitimate?
          </h2>
          {/* Image Area - Made larger and clickable for zoom */}
          <div className="bg-black rounded-lg p-4 mb-8 border-2 border-gray-600 relative">
            <div className="flex justify-center cursor-pointer" onClick={() => setShowZoom(true)}>
              <img
                src={currentImage.src}
                alt="Email screenshot for analysis"
                className="max-w-full max-h-[600px] object-contain rounded" // Increased max-h for larger image
                onError={(e) => {
                  e.target.src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='400' height='300' viewBox='0 0 400 300'%3E%3Crect width='400' height='300' fill='%23333'/%3E%3Ctext x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' fill='white' font-family='Arial' font-size='16'%3EImage: ${currentImage.src}%3C/text%3E%3C/svg%3E";
                }}
              />
            </div>
            <div className="absolute bottom-2 right-2 text-xs text-gray-400">Click to zoom</div> {/* Zoom hint */}
          </div>
          {/* Question - Improved spacing and styling for cleaner look */}
          <div className="mb-8">
            <h3 className="text-lg font-semibold mb-6 text-center">Question: What do you think?</h3> {/* Increased mb */}
            <div className="flex justify-center space-x-12"> {/* Increased space-x for better separation */}
              <label className="flex items-center space-x-3 cursor-pointer p-2 rounded-md hover:bg-gray-700 transition-colors"> {/* Added hover effect */}
                <input
                  type="radio"
                  name="phishingType"
                  value="phishing"
                  checked={selectedAnswer === "phishing"}
                  onChange={(e) => setSelectedAnswer(e.target.value)}
                  className="w-6 h-6 text-blue-600" // Larger radio buttons
                  disabled={showFeedback}
                />
                <span className="text-xl font-medium">Phishing</span> {/* Larger text */}
              </label>
              <label className="flex items-center space-x-3 cursor-pointer p-2 rounded-md hover:bg-gray-700 transition-colors">
                <input
                  type="radio"
                  name="phishingType"
                  value="legitimate"
                  checked={selectedAnswer === "legitimate"}
                  onChange={(e) => setSelectedAnswer(e.target.value)}
                  className="w-6 h-6 text-blue-600"
                  disabled={showFeedback}
                />
                <span className="text-xl font-medium">Legitimate</span>
              </label>
            </div>
          </div>
          {/* Action Buttons - Increased spacing between Submit and Hint */}
          <div className="flex justify-between items-center">
            <div className="flex items-center space-x-16"> {/* Clean, generous spacing */}
              <button
                onClick={handleSubmit}
                disabled={!selectedAnswer || showFeedback}
                className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 px-8 py-3 rounded-lg font-semibold transition-colors" // Larger padding
              >
                Submit
              </button>
              <button
                onClick={() => setShowHint(!showHint)}
                className="bg-gray-700 hover:bg-gray-600 px-6 py-3 rounded-lg font-semibold transition-colors flex items-center space-x-2" // Larger padding
              >
                <span>Hint 🔍</span>
              </button>
            </div>
            {/* Navigation */}
            <div className="flex space-x-4">
              <button
                onClick={onBack}
                disabled={currentIndex === 0}
                className="flex items-center space-x-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 px-6 py-3 rounded-lg transition-colors" // Larger padding
              >
                <span>⬅ Back</span>
              </button>
              <button
                onClick={handleContinue}
                disabled={!showFeedback}
                className="flex items-center space-x-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 px-6 py-3 rounded-lg transition-colors"
              >
                <span>Next ➡</span>
              </button>
            </div>
          </div>
          {/* Hint Section */}
          {showHint && !showFeedback && (
            <div className="mt-8 p-6 bg-yellow-900/20 border border-yellow-600 rounded-lg"> {/* Increased mt and p */}
              <h4 className="font-semibold text-yellow-400 mb-3 text-lg">Hint:</h4> {/* Larger text */}
              <p className="text-yellow-200 text-base">
                Look for: Suspicious sender addresses, urgent language, spelling errors,
                generic greetings, requests for personal information, and mismatched URLs.
              </p>
            </div>
          )}
          {/* Feedback Section */}
          {showFeedback && (
            <div className={`mt-8 p-6 rounded-lg border ${ // Increased mt and p
              isCorrect
                ? 'bg-green-900/20 border-green-500'
                : 'bg-red-900/20 border-red-500'
            }`}>
              <h4 className={`font-bold text-xl mb-3 ${ // Larger text
                isCorrect ? 'text-green-400' : 'text-red-400'
              }`}>
                {isCorrect ? '✅ Correct!' : '❌ Incorrect'}
              </h4>
              <p className="text-gray-200 mb-4 text-base">
                This email is <span className="font-semibold">
                  {currentImage.type === 'phishing' ? 'PHISHING' : 'LEGITIMATE'}
                </span>.
              </p>
              <p className="text-gray-300 text-sm">
                {currentImage.explanation}
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Zoom Modal */}
      {showZoom && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-90 flex items-center justify-center z-50"
          onClick={() => setShowZoom(false)}
        >
          <div className="relative max-w-full max-h-full p-4">
            <img
              src={currentImage.src}
              alt="Zoomed email screenshot"
              className="max-w-[90vw] max-h-[90vh] object-contain"
            />
            <button 
              className="absolute top-4 right-4 text-white text-2xl font-bold"
              onClick={() => setShowZoom(false)}
            >
              ×
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default PhishingImageSlide;