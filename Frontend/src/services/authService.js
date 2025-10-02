import api from "./apiService";

export const loginAPI = (email, password) =>
  api.post("/api/users/login/", { email, password });

export const getMe = (token) =>
  api.get("/api/users/me/", { headers: { Authorization: `Bearer ${token}` } });

export const registerAdmin = (adminData, token) =>
  api.post("/api/users/register/", adminData, {
    headers: { Authorization: `Bearer ${token}` },
  });

export const adminSignup = (signupData) =>
  api.post("/api/users/admin-signup/", signupData);
