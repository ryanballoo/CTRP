import api from "./apiService";

// ✅ UPDATED: Now accepts optional OTP parameter
export const loginAPI = (email, password, otp = null) => {
  const payload = { email, password };
  
  // Include OTP if provided
  if (otp) {
    payload.otp = otp;
  }
  
  return api.post("/api/users/login/", payload);
};

export const getMe = (token) =>
  api.get("/api/users/me/", { headers: { Authorization: `Bearer ${token}` } });

export const registerAdmin = (adminData, token) =>
  api.post("/api/users/register/", adminData, {
    headers: { Authorization: `Bearer ${token}` },
  });

export const adminSignup = (signupData) =>
  api.post("/api/users/admin-signup/", signupData);