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
  const [showResetModal, setShowResetModal] = useState(false);  // ✅ New state
  const [isResetting, setIsResetting] = useState(false);  // ✅ New state

  // Handle input changes
  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  // ✅ NEW: Handle MFA Reset
  const handleMFAReset = async () => {
    setIsResetting(true);
    try {
      const response = await fetch("http://127.0.0.1:8000/api/users/mfa/reset/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: formData.email,
          password: formData.password
        }),
      });

      const data = await response.json();

      if (response.ok && data.status === "MFA_RESET_SUCCESS") {
        toast.success("MFA reset successful! Setting up new authenticator...");
        setShowResetModal(false);
        
        // Redirect to MFA setup with new token
        navigate("/mfa-setup", {
          state: {
            email: formData.email,
            userID: data.userID,
            mfa_setup_token: data.mfa_setup_token,
            isReset: true  // ✅ Flag to show different messaging
          }
        });
      } else {
        toast.error(data.message || "Failed to reset MFA");
      }
    } catch (error) {
      console.error("MFA reset error:", error);
      toast.error("Failed to reset MFA. Please try again.");
    } finally {
      setIsResetting(false);
    }
  };

  // Handle form submission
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
      
      // Pass mfa_setup_token to MFASetup page
      if (error.status === "MFA_NOT_CONFIGURED") {
        toast("First-time login detected. Please set up MFA to continue.", {
          icon: "🔐",
          duration: 4000
        });
        navigate("/mfa-setup", {
          state: {
            email: formData.email,
            userID: error.data?.userID,
            mfa_setup_token: error.data?.mfa_setup_token
          }
        });
        return;
      }
      
      // Check if backend is asking for OTP (MFA already configured)
      if (error.status === "MFA_REQUIRED") {
        setShowOtpInput(true);
      } else if (error.response?.data?.message || error.message) {
        const errorMsg = error.response?.data?.message || error.message || "";
        if (errorMsg.toLowerCase().includes("otp") || 
            errorMsg.toLowerCase().includes("authenticator") ||
            errorMsg.toLowerCase().includes("missing credentials")) {
          setShowOtpInput(true);
        }
      }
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
              
              {/* ✅ NEW: MFA Reset Link */}
              <div className="flex flex-col items-center space-y-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowResetModal(true)}
                  className="text-orange-400 text-sm hover:underline"
                >
                  🔄 Lost access to your authenticator?
                </button>
                
                <button
                  type="button"
                  onClick={() => {
                    setShowOtpInput(false);
                    setFormData(prev => ({ ...prev, otp: "" }));
                  }}
                  className="text-blue-500 text-sm hover:underline"
                >
                  ← Back to login
                </button>
              </div>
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

      {/* ✅ NEW: MFA Reset Confirmation Modal */}
      {showResetModal && (
        <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50 px-4">
          <div className="bg-[#1a1a1a] rounded-lg p-8 max-w-md w-full space-y-6 border border-orange-500/30">
            <div className="text-center">
              <div className="text-5xl mb-4">⚠️</div>
              <h2 className="text-white text-2xl font-semibold mb-2">
                Reset Multi-Factor Authentication?
              </h2>
              <p className="text-gray-300 text-sm">
                This will remove your current authenticator setup and require you to scan a new QR code.
              </p>
            </div>

            <div className="bg-orange-900/30 border border-orange-500 rounded-lg p-4">
              <p className="text-orange-300 text-sm">
                <strong>Warning:</strong> Your old FreeOTP codes will no longer work after this reset.
              </p>
            </div>

            <div className="space-y-3">
              <button
                onClick={handleMFAReset}
                disabled={isResetting}
                className="w-full bg-orange-600 text-white py-3 rounded-md hover:bg-orange-700 transition disabled:opacity-50 disabled:cursor-not-allowed font-medium"
              >
                {isResetting ? "Resetting..." : "Yes, Reset My MFA"}
              </button>
              
              <button
                onClick={() => setShowResetModal(false)}
                disabled={isResetting}
                className="w-full bg-[#2a2a2a] text-white py-3 rounded-md hover:bg-[#3a3a3a] transition font-medium"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default Login;