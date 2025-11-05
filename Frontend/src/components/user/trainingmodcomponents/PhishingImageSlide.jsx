import React, { useState } from "react";

const PhishingImageSlide = ({ onSubmit, onNext, onBack, currentIndex, totalImages }) => {
  // Image data - 3 legitimate, 4 phishing (7 total)
  const images = [
    { id: 1, src: "/images/nonphishing1.png", type: "legitimate", explanation: "This is a legitimate email from a trusted company with proper branding and no urgency tactics." },
    { id: 2, src: "/images/nonphishing2.png", type: "legitimate", explanation: "Legitimate newsletter with clear unsubscribe option and professional formatting." },
    { id: 3, src: "/images/nonphishing3.png", type: "legitimate", explanation: "Official communication with proper sender information and no suspicious links." },
    { id: 4, src: "/images/phishing1.png", type: "phishing", explanation: "Phishing attempt: Urgent language, suspicious sender address, and request for personal information." },
    { id: 5, src: "/images/phishing2.png", type: "phishing", explanation: "Phishing email: Generic greeting, fake security alert, and pressure to act immediately." },
    { id: 6, src: "/images/phishing3.png", type: "phishing", explanation: "Phishing: Poor grammar, fake invoice attachment, and unusual sender domain." },
    { id: 7, src: "/images/phishing4.png", type: "phishing", explanation: "Phishing attempt: Fake package delivery notification with suspicious tracking link." }
  ];

  const [selectedAnswer, setSelectedAnswer] = useState("");
  const [showHint, setShowHint] = useState(false);
  const [showFeedback, setShowFeedback] = useState(false);
  const [isCorrect, setIsCorrect] = useState(false);

  const currentImage = images[currentIndex];
  //const progress = ((currentIndex + 1) / totalImages) * 100;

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
      <div className="max-w-4xl mx-auto">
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

          {/* Image Area */}
          <div className="bg-black rounded-lg p-4 mb-8 border-2 border-gray-600">
            <div className="flex justify-center">
              <img 
                src={currentImage.src} 
                alt="Email screenshot for analysis"
                className="max-w-full max-h-96 object-contain rounded"
                onError={(e) => {
                  e.target.src = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='400' height='300' viewBox='0 0 400 300'%3E%3Crect width='400' height='300' fill='%23333'/%3E%3Ctext x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' fill='white' font-family='Arial' font-size='16'%3EImage: ${currentImage.src}%3C/text%3E%3C/svg%3E";
                }}
              />
            </div>
          </div>

          {/* Question */}
          <div className="mb-8">
            <h3 className="text-lg font-semibold mb-4 text-center">Question: What do you think?</h3>
            <div className="flex justify-center space-x-8">
              <label className="flex items-center space-x-3 cursor-pointer">
                <input
                  type="radio"
                  name="phishingType"
                  value="phishing"
                  checked={selectedAnswer === "phishing"}
                  onChange={(e) => setSelectedAnswer(e.target.value)}
                  className="w-5 h-5 text-blue-600"
                  disabled={showFeedback}
                />
                <span className="text-lg">Phishing</span>
              </label>
              <label className="flex items-center space-x-3 cursor-pointer">
                <input
                  type="radio"
                  name="phishingType"
                  value="legitimate"
                  checked={selectedAnswer === "legitimate"}
                  onChange={(e) => setSelectedAnswer(e.target.value)}
                  className="w-5 h-5 text-blue-600"
                  disabled={showFeedback}
                />
                <span className="text-lg">Legitimate</span>
              </label>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex justify-between items-center">
            <div className="space-x-4">
              <button
                onClick={handleSubmit}
                disabled={!selectedAnswer || showFeedback}
                className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 px-6 py-2 rounded-lg font-semibold transition-colors"
              >
                Submit
              </button>
              <button
                onClick={() => setShowHint(!showHint)}
                className="bg-gray-700 hover:bg-gray-600 px-4 py-2 rounded-lg font-semibold transition-colors flex items-center space-x-2"
              >
                <span>Hint 🔍</span>
              </button>
            </div>

            {/* Navigation */}
            <div className="flex space-x-4">
              <button
                onClick={onBack}
                disabled={currentIndex === 0}
                className="flex items-center space-x-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 px-4 py-2 rounded-lg transition-colors"
              >
                <span>⬅ Back</span>
              </button>
              <button
                onClick={handleContinue}
                disabled={!showFeedback}
                className="flex items-center space-x-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 px-4 py-2 rounded-lg transition-colors"
              >
                <span>Next ➡</span>
              </button>
            </div>
          </div>

          {/* Hint Section */}
          {showHint && !showFeedback && (
            <div className="mt-6 p-4 bg-yellow-900/20 border border-yellow-600 rounded-lg">
              <h4 className="font-semibold text-yellow-400 mb-2">Hint:</h4>
              <p className="text-yellow-200">
                Look for: Suspicious sender addresses, urgent language, spelling errors, 
                generic greetings, requests for personal information, and mismatched URLs.
              </p>
            </div>
          )}

          {/* Feedback Section */}
          {showFeedback && (
            <div className={`mt-6 p-4 rounded-lg border ${
              isCorrect 
                ? 'bg-green-900/20 border-green-500' 
                : 'bg-red-900/20 border-red-500'
            }`}>
              <h4 className={`font-bold text-lg mb-2 ${
                isCorrect ? 'text-green-400' : 'text-red-400'
              }`}>
                {isCorrect ? '✅ Correct!' : '❌ Incorrect'}
              </h4>
              <p className="text-gray-200 mb-3">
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
    </div>
  );
};

export default PhishingImageSlide;