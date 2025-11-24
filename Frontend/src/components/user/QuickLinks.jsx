import React from "react";
import { useNavigate } from "react-router-dom";

function QuickLinks() {
  const navigate = useNavigate();
  
  const modules = [
    { name: "Cybersecurity Basics", id: 1, color: { from: 'from-blue-600', to: 'to-blue-700' } },
    { name: "Phishing Awareness", id: 2, color: { from: 'from-red-600', to: 'to-red-700' } },
    { name: "Incident Response", id: 3, color: { from: 'from-green-600', to: 'to-green-700' } },
  ];

  const handleModuleClick = (moduleId) => {
    navigate(`/modules/${moduleId}`);
  };

  return (
    <div className="mt-8">
      <h2 className="text-white text-xl mb-4">Quick Links to Learning Modules</h2>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {modules.map((module) => {
          return (
            <button
              key={module.id}
              onClick={() => handleModuleClick(module.id)}
              className={`
                bg-gradient-to-r ${module.color.from} ${module.color.to} text-white py-4 px-6 rounded-lg 
                transform transition-all duration-300 ease-in-out
                hover:scale-105 hover:shadow-xl
                border border-white/10
                group
              `}
            >
              <div className="flex items-center justify-center space-x-2">
                <span className="font-medium group-hover:font-semibold transition-all">{module.name}</span>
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
