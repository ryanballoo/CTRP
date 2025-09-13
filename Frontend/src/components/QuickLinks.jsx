import React from "react";

function QuickLinks() {
  const modules = [
    "Phishing Module",
    "Vishing Module",
    "Social Engineering Module",
  ];

  return (
    <div className="mt-8">
      <h2 className="text-white text-xl mb-4">Quick Links to Learning Modules</h2>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {modules.map((module, index) => (
          <button
            key={index}
            className="bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg shadow-md transition"
          >
            Start {module}
          </button>
        ))}
      </div>
    </div>
  );
}

export default QuickLinks;
