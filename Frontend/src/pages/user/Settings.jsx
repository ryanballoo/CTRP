import React, { useContext } from "react";
import Sidebar from "../../components/user/Sidebar";
import { AuthContext } from "../../context/AuthContext";

function Settings() {
  const { logout } = useContext(AuthContext);

  return (
    <div className="flex min-h-screen bg-[#0e0e0e] text-gray-200">
      <Sidebar />
      <main className="flex-1 p-10 ml-64">
        <div className="max-w-5xl mx-auto space-y-8">
          {/* Page Header */}
          <div className="flex items-center justify-between">
            <h1 className="text-4xl font-bold text-white tracking-tight">
              Settings
            </h1>
            <p className="text-gray-400 text-sm">
              Manage your account and preferences
            </p>
          </div>

          {/* Profile Card */}
          <div className="bg-gradient-to-br from-[#1a1a1a] to-[#151515] p-8 rounded-2xl shadow-lg border border-gray-800">
            <div className="flex items-center space-x-5">
              <img
                src="https://i.pravatar.cc/100"
                alt="User Avatar"
                className="w-20 h-20 rounded-full border-2 border-blue-600 shadow-md"
              />
              <div>
                <h2 className="text-2xl font-semibold text-white">
                  Employee Account
                </h2>
                <p className="text-gray-400">cybernest.employee@domain.com</p>
              </div>
            </div>
          </div>

          {/* Logout Section */}
          <div className="bg-[#1a1a1a] p-8 rounded-2xl border border-gray-800 shadow-lg">
            <h2 className="text-2xl font-semibold text-white mb-4">
              Security & Access
            </h2>
            <p className="text-gray-400 mb-6">
              For your security, make sure to log out when you’re done using
              CyberNest.
            </p>

            <button
              onClick={logout}
              className="group relative inline-flex items-center justify-center px-8 py-3 text-lg font-semibold text-white bg-red-600 rounded-lg transition-all duration-200 ease-in-out hover:bg-red-700 focus:ring-2 focus:ring-red-500 focus:ring-offset-2 focus:ring-offset-[#1a1a1a]"
            >
              <span className="absolute inset-0 bg-gradient-to-r from-red-600 to-red-700 opacity-0 group-hover:opacity-100 transition-opacity duration-300 rounded-lg"></span>
              <span className="relative flex items-center gap-2">
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                  strokeWidth={2}
                  stroke="currentColor"
                  className="w-5 h-5"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M15.75 9V5.25A2.25 2.25 0 0013.5 3h-6A2.25 2.25 0 005.25 5.25v13.5A2.25 2.25 0 007.5 21h6a2.25 2.25 0 002.25-2.25V15m3 0l3-3m0 0l-3-3m3 3H9"
                  />
                </svg>
                Logout
              </span>
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}

export default Settings;
