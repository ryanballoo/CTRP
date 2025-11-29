import React from "react";

const PasswordIntroSlide = ({ onNext }) => {
  return (
    <div className="bg-[#1a1a1a] text-white p-8 rounded-lg shadow-lg text-center">
      <h2 className="text-3xl font-bold mb-4">Welcome to Password Security & Authentication</h2>
      <p className="text-gray-300 mb-6">
        Learn how to create strong passwords and understand why password reuse and weak authentication 
        can put your accounts at risk.
      </p>
      <button
        onClick={onNext}
        className="bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-lg font-semibold"
      >
        Start Interactive Training
      </button>
    </div>
  );
};

export default PasswordIntroSlide;