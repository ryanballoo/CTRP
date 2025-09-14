import React from "react";
import { useNavigate } from "react-router-dom";
import logo from "../../assets/logo.png";

function Login() {
  const navigate = useNavigate();


const handleSignIn = (e) => {
    e.preventDefault(); // Prevents form reload
    console.log("Sign In clicked!");
    navigate("/dashboard"); // Redirect to dashboard
  };

  return (
    <div className="relative min-h-screen bg-[#111111] flex flex-col justify-center items-center px-4">
      
      {/* Logo and Title */}
      <div className="absolute top-8 left-1/2 transform -translate-x-1/2 flex items-center space-x-3">
        <img src={logo} alt="CyberNest Logo" className="h-16" />
        <h1 className="text-white text-2xl font-normal">CyberNest Academy</h1>
      </div>

      {/* Login Form */}
      <div className="w-full max-w-md space-y-6">
        <form onSubmit={handleSignIn} className="space-y-6">
        {/* Username Input */}
        <input
          type="text"
          placeholder="Username"
          className="w-full bg-[#1a1a1a] text-white px-4 py-3 rounded-md border border-[#2a2a2a] focus:outline-none focus:ring-2 focus:ring-blue-500"
        />

        {/* Password Input */}
        <input
          type="password"
          placeholder="Password"
          className="w-full bg-[#1a1a1a] text-white px-4 py-3 rounded-md border border-[#2a2a2a] focus:outline-none focus:ring-2 focus:ring-blue-500"
        />

        {/* Forgot Password */}
        <div className="text-left">
          <button
           type="button"
           className="text-blue-500 text-sm hover:underline"
           onClick={() => navigate("/forgot-password")}
          >
            Forgot Password?
          </button>
        </div>
         {/* Sign In Button */}
          <button
            type="submit" // Submit triggers handleSignIn
            className="w-full bg-blue-600 text-white py-3 rounded-md hover:bg-blue-700 transition"
          >
            Sign In
          </button>
        </form>

        {/* Divider */}
        <div className="flex items-center my-4">
          <hr className="flex-grow border-gray-600" />
          <span className="mx-2 text-gray-400">or</span>
          <hr className="flex-grow border-gray-600" />
        </div>

        {/* Sign Up Button */}
        <button 
          onClick={() => navigate('/signup')}
          className="w-full bg-blue-600 text-white py-3 rounded-md hover:bg-blue-700 transition"
        >
          Sign Up
        </button>
      </div>
    </div>
  );
}

export default Login;