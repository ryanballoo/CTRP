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
    password: "",
    otp: ""
  });
  const [isLoading, setIsLoading] = useState(false);
  const [showOtpInput, setShowOtpInput] = useState(false);

  // Handle input changes
  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  // Handle form submission
  // Frontend/src/pages/auth/Login.jsx - UPDATE the MFA_NOT_CONFIGURED handler

// ... (keep all existing code, just update this section)

const handleSignIn = async (e) => {
  e.preventDefault();
  
  // Basic validation
  if (!formData.email || !formData.password) {
    toast.error("Please fill in all fields");
    return;
  }

  // If OTP input is showing, require OTP
  if (showOtpInput) {
    if (!formData.otp || formData.otp.length !== 6) {
      toast.error("Please enter a valid 6-digit OTP code");
      return;
    }
  }

  setIsLoading(true);
  try {
    // Pass OTP if we have it
    const otpValue = showOtpInput && formData.otp ? formData.otp : null;
    
    await login(formData.email, formData.password, otpValue);
    
    // Navigation will be handled by AuthContext based on user role
  } catch (error) {
    console.error("Login error:", error);
    
    // ✅ UPDATED: Pass mfa_setup_token to MFASetup page
    if (error.status === "MFA_NOT_CONFIGURED") {
      toast("First-time login detected. Please set up MFA to continue.", {
        icon: "🔐",
        duration: 4000
      });
      // Redirect to MFA setup page with token
      navigate("/mfa-setup", {
        state: {
          email: formData.email,
          userID: error.data?.userID,
          mfa_setup_token: error.data?.mfa_setup_token  // ✅ Add this
        }
      });
      return;
    }
    
    // Check if backend is asking for OTP (MFA already configured)
    if (error.status === "MFA_REQUIRED") {
      setShowOtpInput(true);
      // Don't show toast - just reveal OTP input
    } else if (error.response?.data?.message || error.message) {
      // Check if error message mentions OTP/MFA
      const errorMsg = error.response?.data?.message || error.message || "";
      if (errorMsg.toLowerCase().includes("otp") || 
          errorMsg.toLowerCase().includes("authenticator") ||
          errorMsg.toLowerCase().includes("missing credentials")) {
        setShowOtpInput(true);
      }
    }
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
            disabled={isLoading || showOtpInput}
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
            disabled={isLoading || showOtpInput}
            className="w-full bg-[#1a1a1a] text-white px-4 py-3 rounded-md border border-[#2a2a2a] focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
            autoComplete="current-password"
          />

          {/* OTP Input - Only shown when MFA is already configured */}
          {showOtpInput && (
            <div className="space-y-2">
              <input
                type="text"
                name="otp"
                placeholder="Enter 6-digit OTP code"
                value={formData.otp}
                onChange={handleInputChange}
                disabled={isLoading}
                maxLength="6"
                pattern="[0-9]{6}"
                className="w-full bg-[#1a1a1a] text-white px-4 py-3 rounded-md border border-[#2a2a2a] focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 text-center tracking-widest"
                autoComplete="one-time-code"
                autoFocus
              />
              <p className="text-gray-400 text-sm text-center">
                Open your authenticator app and enter the 6-digit code
              </p>
              <button
                type="button"
                onClick={() => {
                  setShowOtpInput(false);
                  setFormData(prev => ({ ...prev, otp: "" }));
                }}
                className="w-full text-blue-500 text-sm hover:underline"
              >
                ← Back to login
              </button>
            </div>
          )}

          {/* Forgot Password - Hide when showing OTP */}
          {!showOtpInput && (
            <div className="text-left">
              <button
                type="button"
                className="text-blue-500 text-sm hover:underline"
                onClick={() => navigate("/forgot-password")}
              >
                Forgot Password?
              </button>
            </div>
          )}

          {/* Sign In Button */}
          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-blue-600 text-white py-3 rounded-md hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? "Signing In..." : showOtpInput ? "Verify OTP" : "Sign In"}
          </button>
        </form>

        {/* Divider - Hide when showing OTP */}
        {!showOtpInput && (
          <>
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
          </>
        )}
      </div>
    </div>
  );
}

export default Login;