import React from "react";
import logo from "../assets/logo.png";

function SignUp() {
  return (
    <div className="relative min-h-screen bg-[#111111] flex flex-col justify-center items-center px-4">
      
      {/* Logo and Title */}
      <div className="absolute top-8 left-1/2 transform -translate-x-1/2 flex items-center space-x-3">
        <img src={logo} alt="CyberNest Logo" className="h-16" />
        <h1 className="text-white text-2xl font-normal">CyberNest Academy</h1>
      </div>

      {/* Sign Up Form Container */}
      <div className="w-full max-w-md space-y-6">
        <h2 className="text-white text-xl text-center">Create Your Account</h2>
        {/* Form components will go here in next steps */}
      </div>
    </div>
  );
}

export default SignUp;
