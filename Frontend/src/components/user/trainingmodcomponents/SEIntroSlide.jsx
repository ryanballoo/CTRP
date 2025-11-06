// Frontend/src/components/user/trainingmodcomponents/SEIntroSlide.jsx
import React from "react";

const SEIntroSlide = ({ onNext }) => {
  return (
    <div className="bg-[#1a1a1a] text-white rounded-lg p-8 text-center">
      <h2 className="text-3xl font-bold mb-4">Social Engineering Awareness</h2>
      <p className="text-gray-300 mb-6">
        Social engineering attacks manipulate human behavior to gain access to systems or information.
        In this module, you'll learn how to recognize and respond to these tactics.
      </p>
      <button
        onClick={onNext}
        className="bg-blue-600 hover:bg-blue-700 px-6 py-2 rounded-lg font-semibold transition-colors"
      >
        Begin Quiz
      </button>
    </div>
  );
};

export default SEIntroSlide;