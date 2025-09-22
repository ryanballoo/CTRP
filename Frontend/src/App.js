import { Routes, Route} from "react-router-dom";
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

function App() {
    return (
        <Routes>
            <Route path="/" element={<Login />} />
            <Route path="/signup" element={<SignUp />} />
            <Route path="/forgot-password" element={<ForgotPassword />} /> {/* Added route */}
            <Route path="/dashboard" element={<UserDashboard />} /> {/* User Dashboard */}
            <Route path="/modules" element={<TrainingModules />} />
            <Route path="/risk-score" element={<RiskScore />} />
            <Route path="/alerts" element={<Alerts />} />
            <Route path="/settings" element={<Settings />} />
            
            {/* Admin Routes */}
            <Route path="/admin/dashboard" element={<AdminDashboard />} />
            <Route path="/admin/alerts" element={<div className="min-h-screen bg-gray-900 text-white flex items-center justify-center"><h1>Admin Alerts - Coming Soon</h1></div>} />
            <Route path="/admin/settings" element={<div className="min-h-screen bg-gray-900 text-white flex items-center justify-center"><h1>Admin Settings - Coming Soon</h1></div>} />
        </Routes>
    );
}

export default App;