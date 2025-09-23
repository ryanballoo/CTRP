import React, { useState, useContext } from "react";
import { useNavigate } from "react-router-dom";
import { AuthContext } from "../../context/AuthContext";
import { toast } from "react-hot-toast";
import logo from "../../assets/logo.png";

function Login() {
  const navigate = useNavigate();
  const { login } = useContext(AuthContext);
  
  // Form state management
  const [formData, setFormData] = useState({
    email: "",
    password: ""
  });
  const [isLoading, setIsLoading] = useState(false);

  // Handle input changes
  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  // Handle form submission
  const handleSignIn = async (e) => {
    e.preventDefault();
    
    // Basic validation
    if (!formData.email || !formData.password) {
      toast.error("Please fill in all fields");
      return;
    }

    setIsLoading(true);
    try {
      await login(formData.email, formData.password);
      // Navigation will be handled by AuthContext based on user role
    } catch (error) {
      console.error("Login error:", error);
      // Error handling is done in AuthContext with toast
    } finally {
      setIsLoading(false);
    }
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
        {/* Email Input */}
        <input
          type="email"
          name="email"
          placeholder="Email"
          value={formData.email}
          onChange={handleInputChange}
          disabled={isLoading}
          className="w-full bg-[#1a1a1a] text-white px-4 py-3 rounded-md border border-[#2a2a2a] focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          autoComplete="email"
        />

        {/* Password Input */}
        <input
          type="password"
          name="password"
          placeholder="Password"
          value={formData.password}
          onChange={handleInputChange}
          disabled={isLoading}
          className="w-full bg-[#1a1a1a] text-white px-4 py-3 rounded-md border border-[#2a2a2a] focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          autoComplete="current-password"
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
            type="submit"
            disabled={isLoading}
            className="w-full bg-blue-600 text-white py-3 rounded-md hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? "Signing In..." : "Sign In"}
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