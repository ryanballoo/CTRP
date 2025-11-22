import { Routes, Route} from "react-router-dom";
import { useEffect } from "react";
import Login from "./pages/auth/Login";
import SignUp from "./pages/auth/SignUp";
import ForgotPassword from "./pages/auth/ForgotPassword";
import MFASetup from "./pages/auth/MFASetup"; // ✅ ADD THIS IMPORT
import sessionTracker from "./utils/sessionTracker";
import UserDashboard from "./pages/user/Dashboard";
import TrainingModules from "./pages/user/TrainingModules";
import ModuleDetail from "./pages/user/ModuleDetail";
import QuizPage from "./pages/user/QuizPage";
import RiskScore from "./pages/user/RiskScore";
import Alerts from "./pages/user/Alerts";
import Settings from "./pages/user/Settings";
// Admin Components
import AdminDashboard from "./pages/admin/Dashboard";
import AdminSettings from "./pages/admin/AdminSettings";
import PhishingManagement from "./pages/admin/PhishingManagement";
import AdminAlerts from "./pages/admin/Alerts";
import SimulationAnalytics from "./pages/admin/SimulationAnalytics";

// Protected Route Component
import ProtectedRoute from "./components/ProtectedRoute";

function App() {
    useEffect(() => {
        // Start session tracking when app loads
        const token = localStorage.getItem('token');
        if (token) {
            sessionTracker.startSession();
        }
    }, []);

    return (
        <Routes>
            {/* Public Routes */}
            <Route path="/" element={<Login />} />
            <Route path="/signup" element={<SignUp />} />
            <Route path="/forgot-password" element={<ForgotPassword />} />
            <Route path="/mfa-setup" element={<MFASetup />} /> {/* ✅ ADD THIS ROUTE */}
            
            {/* Protected User Routes */}
            <Route path="/dashboard" element={
                <ProtectedRoute>
                    <UserDashboard />
                </ProtectedRoute>
            } />
            <Route path="/modules" element={
                <ProtectedRoute>
                    <TrainingModules />
                </ProtectedRoute>
            } />
            <Route path="/modules/:id" element={
                <ProtectedRoute>
                    <ModuleDetail />
                </ProtectedRoute>
            } />
            <Route path="/modules/:id/quiz" element={
                <ProtectedRoute>
                    <QuizPage />
                </ProtectedRoute>
            } />
            <Route path="/risk-score" element={
                <ProtectedRoute>
                    <RiskScore />
                </ProtectedRoute>
            } />
            <Route path="/alerts" element={
                <ProtectedRoute>
                    <Alerts />
                </ProtectedRoute>
            } />
            <Route path="/settings" element={
                <ProtectedRoute>
                    <Settings />
                </ProtectedRoute>
            } />
            {/* Protected Admin Routes */}
            <Route path="/admin/dashboard" element={
                <ProtectedRoute requiredRole="SECURITYADMIN">
                    <AdminDashboard />
                </ProtectedRoute>
            } />
            <Route path="/admin/phishing" element={
                <ProtectedRoute requiredRole="SECURITYADMIN">
                    <PhishingManagement />
                </ProtectedRoute>
            } />
            <Route path="/admin/alerts" element={
                <ProtectedRoute requiredRole="SECURITYADMIN">
                    <AdminAlerts />
                </ProtectedRoute>
            } />
            <Route path="/admin/settings" element={
                <ProtectedRoute requiredRole="SECURITYADMIN">
                    <AdminSettings />
                </ProtectedRoute>
            } />
            <Route path="/admin/simulation-analytics" element={
                <ProtectedRoute requiredRole="SECURITYADMIN">
                    <SimulationAnalytics />
                </ProtectedRoute>
            } />
        </Routes>
    );
}

export default App;