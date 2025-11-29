import React, { createContext, useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import jwtDecode from "jwt-decode";
import { loginAPI } from "../services/authService";
import { toast } from "react-hot-toast";
import sessionTracker from "../utils/sessionTracker";

export const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem("token") || null);
  const [loading, setLoading] = useState(true);

  // Decode token to get user info
  const decodeToken = (token) => {
    try {
      return jwtDecode(token);
    } catch (e) {
      return null;
    }
  };

  /**
   * Login function - now supports MFA with OTP
   * @param {string} email - User's email
   * @param {string} password - User's password
   * @param {string|null} otp - Optional 6-digit OTP code
   */
  const login = async (email, password, otp = null) => {
    try {
      // ✅ Call loginAPI with OTP parameter
      const res = await loginAPI(email, password, otp);
      const data = res.data;

      // ✅ Handle MFA_NOT_CONFIGURED (first-time login, needs setup)
      if (data.status === "MFA_NOT_CONFIGURED") {
        const error = new Error("MFA_NOT_CONFIGURED");
        error.status = "MFA_NOT_CONFIGURED";
        error.data = data;
        throw error; // Login.jsx will redirect to MFA setup
      }

      // ✅ Handle MFA_REQUIRED (MFA configured, asking for OTP)
      if (data.status === "MFA_REQUIRED") {
        const error = new Error("MFA_REQUIRED");
        error.status = "MFA_REQUIRED";
        error.data = data;
        throw error; // Login.jsx will show OTP input
      }

      // ✅ Handle successful Keycloak authentication
      if (data.status === "SUCCESS") {
        // Store Keycloak tokens
        const accessToken = data.access_token;
        const refreshToken = data.refresh_token;
        
        localStorage.setItem("token", accessToken);
        localStorage.setItem("refresh_token", refreshToken);
        
        setToken(accessToken);

        // ✅ Get role from response (backend sends it) - more reliable than decoding token
        const userID = data.userID;
        const role = data.role;  // Backend now includes this
        const email = data.email;

        const userData = { userID, role, email };
        setUser(userData);
        localStorage.setItem("user", JSON.stringify(userData));

        // Redirect based on role
        if (role === "SECURITYADMIN") {
          navigate("/admin/dashboard");
        } else {
          navigate("/dashboard");
        }

        toast.success("Login successful!");
        return data;
      }

      // Handle other errors
      throw new Error(data.error || data.message || "Login failed");

    } catch (err) {
      // ✅ CRITICAL: Re-throw MFA_REQUIRED WITHOUT showing error toast
      if (err.status === "MFA_REQUIRED") {
        throw err; // Let Login.jsx handle this
      }

      // ✅ Only show error toast for actual errors (not MFA_REQUIRED)
      const errorMessage = err.response?.data?.error || 
                          err.response?.data?.message || 
                          err.message || 
                          "Login failed";
      
      console.error("Login error:", err);
      toast.error(errorMessage);
      throw err;
    }
  };

  const logout = async () => {
    // End session tracking before logout
    await sessionTracker.endSessionOnLogout();
    
    localStorage.removeItem("token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user");
    setToken(null);
    setUser(null);
    navigate("/login");
    toast.success("Logged out successfully");
  };

  // Auto-load user if token exists
  useEffect(() => {
    if (token) {
      const decoded = decodeToken(token);
      if (decoded) {
        const userID = decoded.userID || decoded.user_id;
        const role = decoded.role;
        const storedUser = localStorage.getItem("user");
        
        if (storedUser) {
          setUser(JSON.parse(storedUser));
        } else {
          setUser({ userID, role });
        }
      } else {
        // Token is invalid, clear it
        localStorage.removeItem("token");
        localStorage.removeItem("refresh_token");
        localStorage.removeItem("user");
        setToken(null);
        setUser(null);
      }
    }
    setLoading(false);
  }, [token]);

  return (
    <AuthContext.Provider value={{ 
      user, 
      token, 
      login, 
      logout, 
      loading,
      setToken, 
      setUser 
    }}>
      {children}
    </AuthContext.Provider>
  );
};