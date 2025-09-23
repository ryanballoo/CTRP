import { Routes, Route } from "react-router-dom";
import Login from "./pages/auth/Login";
import SignUp from "./pages/auth/SignUp";
import ForgotPassword from "./pages/auth/ForgotPassword";
import UserDashboard from "./pages/user/Dashboard";
import TrainingModules from "./pages/user/TrainingModules";
import RiskScore from "./pages/user/RiskScore";
import Alerts from "./pages/user/Alerts";
import Settings from "./pages/user/Settings";

// Admin Components
import AdminDashboard from "./pages/admin/Dashboard";

import { ProtectedRoute } from "./components/common/ProtectedRoute"; // <-- import ProtectedRoute

function App() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/" element={<Login />} />
      <Route path="/signup" element={<SignUp />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />

      {/* User Protected Routes */}
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute role="user">
            <UserDashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/modules"
        element={
          <ProtectedRoute role="user">
            <TrainingModules />
          </ProtectedRoute>
        }
      />
      <Route
        path="/risk-score"
        element={
          <ProtectedRoute role="user">
            <RiskScore />
          </ProtectedRoute>
        }
      />
      <Route
        path="/alerts"
        element={
          <ProtectedRoute role="user">
            <Alerts />
          </ProtectedRoute>
        }
      />
      <Route
        path="/settings"
        element={
          <ProtectedRoute role="user">
            <Settings />
          </ProtectedRoute>
        }
      />

      {/* Admin Protected Routes */}
      <Route
        path="/admin/dashboard"
        element={
          <ProtectedRoute role="admin">
            <AdminDashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin/alerts"
        element={
          <ProtectedRoute role="admin">
            <div className="min-h-screen bg-gray-900 text-white flex items-center justify-center">
              <h1>Admin Alerts - Coming Soon</h1>
            </div>
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin/settings"
        element={
          <ProtectedRoute role="admin">
            <div className="min-h-screen bg-gray-900 text-white flex items-center justify-center">
              <h1>Admin Settings - Coming Soon</h1>
            </div>
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}

export default App;
