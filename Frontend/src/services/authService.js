import api from "./apiService";

// ✅ UPDATED: Now accepts optional OTP parameter
export const loginAPI = async (email, password, otp = null) => {
  const payload = { email, password };
  
  // Include OTP if provided
  if (otp) {
    payload.otp = otp;
  }
  
  const response = await api.post("/api/users/login/", payload);
  
  // Track login after successful authentication
  if (response.data.success) {
    try {
      await api.post('/api/analytics/track-login/');
    } catch (error) {
      console.warn('Failed to track login:', error);
    }
  }
  
  return response;
};

export const getMe = (token) =>
  api.get("/api/users/me/", { headers: { Authorization: `Bearer ${token}` } });

export const registerAdmin = (adminData, token) =>
  api.post("/api/users/register/", adminData, {
    headers: { Authorization: `Bearer ${token}` },
  });

export const adminSignup = (signupData) =>
  api.post("/api/users/admin-signup/", signupData);