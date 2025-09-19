import React, { createContext, useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
// AuthContext.jsx
import jwtDecode from "jwt-decode"; // works with v3.1.2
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
      const { token, user } = res.data;
      localStorage.setItem("token", token);
      setToken(token);
      setUser(user);

      // Redirect based on role
      if (user.role === "admin") navigate("/admin/dashboard");
      else navigate("/dashboard");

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
        setUser({ user_id: decoded.user_id, role: decoded.role });
      } else {
        logout();
      }
    }
  }, [token]);

  return (
    <AuthContext.Provider value={{ user, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};
