import React from "react";
import Sidebar from "../../components/user/Sidebar";

function TrainingModules() {
  return (
    <div className="flex">
      <Sidebar />
      <div className="flex-1 bg-[#111111] p-6">
        <div className="max-w-7xl mx-auto">
          <h1 className="text-3xl font-bold text-white mb-6">Training Modules</h1>
          <div className="bg-[#1a1a1a] p-6 rounded-lg shadow-lg">
            <p className="text-gray-300">Training modules coming soon...</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default TrainingModules;