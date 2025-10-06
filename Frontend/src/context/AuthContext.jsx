import React, { createContext, useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import jwtDecode from "jwt-decode"; // default import for v3.1.2
import { loginAPI } from "../services/authService";
import { toast } from "react-hot-toast";

export const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem("token") || null);

  // Decode token to get user info
  const decodeToken = (token) => {
    try {
      return jwtDecode(token);
    } catch (e) {
      return null;
    }
  };

  // Login function
  const login = async (email, password) => {
    try {
      const res = await loginAPI(email, password);
      const { token, userID, role } = res.data; // Backend returns token, userID, role
      localStorage.setItem("token", token);
      setToken(token);
      setUser({ userID, role });

      // Redirect based on role - admin users go to admin dashboard
      if (role === "SECURITYADMIN") {
        navigate("/admin/dashboard");
      } else {
        navigate("/dashboard"); // Regular users go to user dashboard
      }

      toast.success("Logged in successfully!");
    } catch (err) {
      toast.error(err.response?.data?.error || "Login failed");
      throw err;
    }
  };

  const logout = () => {
    localStorage.removeItem("token");
    setToken(null);
    setUser(null);
    navigate("/login");
  };

  // Auto-load user if token exists
  useEffect(() => {
    if (token) {
      const decoded = decodeToken(token);
      if (decoded) {
        // Use userID field to match the login function and backend expectations
        const userID = decoded.userID || decoded.user_id;
        const role = decoded.role;
        setUser({ userID, role });
      } else {
        // Token is invalid, clear it
        localStorage.removeItem("token");
        setToken(null);
        setUser(null);
      }
    }
  }, [token]);

  return (
    <AuthContext.Provider value={{ user, token, login, logout, setToken, setUser }}>
      {children}
    </AuthContext.Provider>
  );
};
