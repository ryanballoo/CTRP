// Frontend/src/pages/auth/MFASetup.jsx - WITH AUTO-LOGIN

import React, { useState, useEffect, useContext } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { toast } from "react-hot-toast";
import { AuthContext } from "../../context/AuthContext";  // ✅ Import AuthContext
import logo from "../../assets/logo.png";

function MFASetup() {
  const navigate = useNavigate();
  const location = useLocation();
  const { setToken, setUser } = useContext(AuthContext);  // ✅ Get auth functions
  const { email, userID, mfa_setup_token, isReset } = location.state || {};  // ✅ Add isReset flag

  const [qrCode, setQrCode] = useState(null);
  const [secret, setSecret] = useState(null);
  const [otp, setOtp] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [isVerifying, setIsVerifying] = useState(false);
  const [isVerified, setIsVerified] = useState(false);
  const [instructions, setInstructions] = useState([]);
  const [dashboardPath, setDashboardPath] = useState("/dashboard");  // ✅ Store redirect path

  // Fetch QR code on mount
  useEffect(() => {
    if (!email || !userID || !mfa_setup_token) {
      toast.error("Missing authentication. Please log in again.");
      navigate("/login");
      return;
    }

    fetchQRCode();
  }, [email, userID, mfa_setup_token]);

  const fetchQRCode = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/api/users/mfa/qr-code/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${mfa_setup_token}`,
        },
        body: JSON.stringify({ email, userID }),
      });

      const data = await response.json();

      if (response.ok) {
        if (data.totp_configured) {
          toast.success("MFA already configured!");
          navigate("/login");
        } else {
          setQrCode(data.qr_code);
          setSecret(data.secret);
          setInstructions(data.instructions || []);
        }
      } else {
        toast.error(data.message || "Failed to generate QR code");
        if (response.status === 401) {
          navigate("/login");
        }
      }
    } catch (error) {
      console.error("QR code fetch error:", error);
      toast.error("Failed to load MFA setup");
    } finally {
      setIsLoading(false);
    }
  };

  const handleVerify = async () => {
    if (!otp || otp.length !== 6) {
      toast.error("Please enter a valid 6-digit code");
      return;
    }

    setIsVerifying(true);
    try {
      const response = await fetch("http://127.0.0.1:8000/api/users/mfa/verify-setup/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${mfa_setup_token}`,
        },
        body: JSON.stringify({ email, otp, secret }),
      });

      const data = await response.json();

      if (response.ok && data.status === "SUCCESS") {
        setIsVerified(true);
        
        // ✅ Backend now returns full JWT token and role - store them
        if (data.access_token && data.role) {
          // Store tokens in localStorage
          localStorage.setItem("token", data.access_token);
          localStorage.setItem("refresh_token", data.refresh_token);
          
          // Set auth context
          setToken(data.access_token);
          
          // Store user data
          const userData = { 
            userID: data.userID, 
            role: data.role, 
            email: data.email 
          };
          setUser(userData);
          localStorage.setItem("user", JSON.stringify(userData));
          
          // Determine redirect path based on role
          const redirectPath = data.role === "SECURITYADMIN" 
            ? "/admin/dashboard" 
            : "/dashboard";
          setDashboardPath(redirectPath);
          
          toast.success("MFA setup complete! Redirecting to dashboard...");
        } else {
          toast.success("MFA setup complete!");
        }
        
      } else {
        // ✅ FIXED: Check error type before redirecting
        if (response.status === 401) {
          // Check if it's an invalid OTP vs expired token
          const errorMsg = data.error || data.message || "";
          
          if (errorMsg.toLowerCase().includes("invalid otp") || 
              errorMsg.toLowerCase().includes("incorrect")) {
            // ✅ Invalid OTP - stay on page, let user retry
            toast.error("Invalid OTP code. Please check your authenticator and try again.");
            setOtp("");  // Clear the input for retry
          } else {
            // ✅ Token expired or other auth error - redirect to login
            toast.error("Session expired. Please log in again.");
            navigate("/login");
          }
        } else {
          // Other errors (not 401)
          toast.error(data.message || "Verification failed. Please try again.");
        }
      }
    } catch (error) {
      console.error("Verification error:", error);
      toast.error("Verification failed. Please try again.");
    } finally {
      setIsVerifying(false);
    }
  };

  const handleContinueToDashboard = () => {
    // ✅ Navigate to the correct dashboard
    navigate(dashboardPath);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#111111] flex items-center justify-center">
        <div className="text-white text-xl">Loading MFA setup...</div>
      </div>
    );
  }

  return (
    <div className="relative min-h-screen bg-[#111111] flex flex-col justify-center items-center px-4 py-8">
      
      {/* Logo and Title */}
      <div className="absolute top-8 left-1/2 transform -translate-x-1/2 flex items-center space-x-3">
        <img src={logo} alt="CyberNest Logo" className="h-16" />
        <h1 className="text-white text-2xl font-normal">CyberNest Academy</h1>
      </div>

      {/* MFA Setup Card */}
      <div className="w-full max-w-3xl bg-[#1a1a1a] rounded-lg p-8 space-y-6 mt-16">
        
        {/* Header */}
        <div className="text-center space-y-2">
          <h2 className="text-white text-3xl font-semibold">
            {isVerified ? "Setup Complete!" : isReset ? "Reset Your Authenticator" : "Set Up Two-Factor Authentication"}
          </h2>
          <p className="text-gray-400">
            {isVerified 
              ? "Your account is now secured with MFA"
              : isReset 
              ? "Scan the new QR code with FreeOTP to reconfigure your authenticator"
              : "Secure your account with MFA using FreeOTP authenticator app"
            }
          </p>
          {!isVerified && !isReset && (
            <div className="bg-red-900/30 border border-red-500 rounded-lg p-3 mt-4">
              <p className="text-red-300 text-sm font-medium">
                ⚠️ This step is MANDATORY. You cannot access the platform without completing MFA setup.
              </p>
            </div>
          )}
          {!isVerified && isReset && (
            <div className="bg-orange-900/30 border border-orange-500 rounded-lg p-3 mt-4">
              <p className="text-orange-300 text-sm font-medium">
                🔄 Your old authenticator codes have been invalidated. Please scan the new QR code below.
              </p>
            </div>
          )}
        </div>

        {!isVerified ? (
          <>
            {/* Step 1: Download FreeOTP */}
            <div className="bg-[#222222] rounded-lg p-6 space-y-4">
              <div className="flex items-start space-x-3">
                <div className="bg-blue-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">
                  1
                </div>
                <div className="flex-1">
                  <h3 className="text-white text-xl font-medium mb-3">Download FreeOTP Authenticator</h3>
                  <p className="text-gray-300 mb-4">
                    Download and install FreeOTP from your device's app store:
                  </p>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <a 
                      href="https://apps.apple.com/us/app/freeotp-authenticator/id872559395"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="bg-[#1a1a1a] hover:bg-[#2a2a2a] border border-gray-700 rounded-lg p-4 flex items-center space-x-3 transition"
                    >
                      <div className="text-4xl">🍎</div>
                      <div>
                        <p className="text-white font-medium">iOS (iPhone/iPad)</p>
                        <p className="text-gray-400 text-sm">Download from App Store</p>
                      </div>
                    </a>
                    <a 
                      href="https://play.google.com/store/apps/details?id=org.fedorahosted.freeotp"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="bg-[#1a1a1a] hover:bg-[#2a2a2a] border border-gray-700 rounded-lg p-4 flex items-center space-x-3 transition"
                    >
                      <div className="text-4xl">🤖</div>
                      <div>
                        <p className="text-white font-medium">Android</p>
                        <p className="text-gray-400 text-sm">Download from Play Store</p>
                      </div>
                    </a>
                  </div>
                </div>
              </div>
            </div>

            {/* Step 2: Scan QR Code */}
            <div className="bg-[#222222] rounded-lg p-6 space-y-4">
              <div className="flex items-start space-x-3">
                <div className="bg-blue-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">
                  2
                </div>
                <div className="flex-1">
                  <h3 className="text-white text-xl font-medium mb-3">Scan the QR Code</h3>
                  <p className="text-gray-300 mb-4">
                    Open FreeOTP, tap the <span className="font-bold text-blue-400">"+"</span> button, and scan this QR code:
                  </p>
                  
                  {/* QR Code Display */}
                  <div className="flex flex-col items-center space-y-4">
                    <div className="bg-white p-6 rounded-lg shadow-lg">
                      {qrCode ? (
                        <img src={qrCode} alt="MFA QR Code" className="w-64 h-64" />
                      ) : (
                        <div className="w-64 h-64 flex items-center justify-center">
                          <div className="text-center">
                            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-gray-500 mx-auto mb-3"></div>
                            <p className="text-gray-500 text-sm">Loading QR code...</p>
                          </div>
                        </div>
                      )}
                    </div>
                    
                    <p className="text-gray-400 text-sm text-center">
                      Having trouble? Contact support for assistance.
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Step 3: Verify Code */}
            <div className="bg-[#222222] rounded-lg p-6 space-y-4">
              <div className="flex items-start space-x-3">
                <div className="bg-blue-600 text-white rounded-full w-8 h-8 flex items-center justify-center font-bold flex-shrink-0">
                  3
                </div>
                <div className="flex-1">
                  <h3 className="text-white text-xl font-medium mb-3">Verify Your Setup</h3>
                  <p className="text-gray-300 mb-4">
                    Enter the 6-digit code shown in FreeOTP to complete setup:
                  </p>
                  
                  <div className="space-y-4">
                    <input
                      type="text"
                      value={otp}
                      onChange={(e) => setOtp(e.target.value.replace(/\D/g, "").slice(0, 6))}
                      placeholder="000000"
                      maxLength="6"
                      className="w-full bg-[#1a1a1a] text-white px-4 py-4 rounded-md border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 text-center tracking-widest text-2xl font-mono"
                      autoComplete="one-time-code"
                    />

                    <button
                      onClick={handleVerify}
                      disabled={isVerifying || otp.length !== 6}
                      className="w-full bg-blue-600 text-white py-4 rounded-md hover:bg-blue-700 transition disabled:opacity-50 disabled:cursor-not-allowed font-medium text-lg"
                    >
                      {isVerifying ? "Verifying..." : "Verify and Complete Setup"}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </>
        ) : (
          /* Success State */
          <div className="text-center py-8 space-y-6">
            <div className="flex justify-center">
              <div className="bg-green-600 rounded-full p-6">
                <svg className="w-16 h-16 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                </svg>
              </div>
            </div>
            
            <div className="space-y-2">
              <h3 className="text-white text-2xl font-semibold">Two-Factor Authentication Enabled!</h3>
              <p className="text-gray-300">
                Your account is now protected with MFA. You'll need to enter a code from FreeOTP each time you log in.
              </p>
            </div>

            <div className="bg-[#222222] rounded-lg p-6 space-y-3">
              <h4 className="text-white font-medium">What happens next?</h4>
              <ul className="text-left text-gray-300 space-y-2">
                <li className="flex items-start">
                  <span className="text-green-400 mr-2">✓</span>
                  <span>You're now logged in and ready to use the platform</span>
                </li>
                <li className="flex items-start">
                  <span className="text-green-400 mr-2">✓</span>
                  <span>Next time you log in, you'll need your password + FreeOTP code</span>
                </li>
                <li className="flex items-start">
                  <span className="text-green-400 mr-2">✓</span>
                  <span>Keep your phone with FreeOTP installed handy when logging in</span>
                </li>
              </ul>
            </div>

            <button
              onClick={handleContinueToDashboard}
              className="w-full bg-green-600 text-white py-4 rounded-md hover:bg-green-700 transition font-medium text-lg"
            >
              Continue to Dashboard →
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default MFASetup;