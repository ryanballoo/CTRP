import React from "react";
import Sidebar from "../../components/user/Sidebar";

function RiskScore() {
  return (
    <div className="flex min-h-screen bg-[#111111]">
      <Sidebar />
      <div className="flex-1 p-6 ml-64">
        <div className="max-w-7xl mx-auto pb-8">
          <h1 className="text-3xl font-bold text-white mb-6">Risk Score</h1>
          <div className="bg-[#1a1a1a] p-6 rounded-lg shadow-lg">
            <p className="text-gray-300">Risk score analysis coming soon...</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default RiskScore;