// src/services/apiService.js
import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000", // 🔹 matches your backend
  headers: {
    "Content-Type": "application/json",
  },
});

// JWT token interceptor
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("jwtToken");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
