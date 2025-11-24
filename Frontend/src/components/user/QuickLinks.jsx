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
        {modules.map((module, index) => {
          const colors = [
            { bg: 'bg-blue-600', hover: 'hover:bg-blue-700', from: 'from-blue-600', to: 'to-blue-700' },
            { bg: 'bg-green-600', hover: 'hover:bg-green-700', from: 'from-green-600', to: 'to-green-700' },
            { bg: 'bg-purple-600', hover: 'hover:bg-purple-700', from: 'from-purple-600', to: 'to-purple-700' }
          ];
          const color = colors[index % colors.length];
          
          return (
            <button
              key={index}
              className={`
                bg-gradient-to-r ${color.from} ${color.to} text-white py-4 px-6 rounded-lg 
                transform transition-all duration-300 ease-in-out
                hover:scale-105 hover:shadow-xl
                border border-white/10
                group
              `}
            >
              <div className="flex items-center justify-center space-x-2">
                <span className="font-medium group-hover:font-semibold transition-all">Start {module}</span>
                <div className="w-2 h-2 bg-white rounded-full opacity-0 group-hover:opacity-100 transition-opacity"></div>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}

export default QuickLinks;
