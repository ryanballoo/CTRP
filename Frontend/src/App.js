import { Routes, Route } from "react-router-dom";

// Updated paths to match new structure
import Login from "./pages/auth/Login";
import SignUp from "./pages/auth/SignUp";
import ForgotPassword from "./pages/auth/ForgotPassword";
import UserDashboard from "./pages/user/Dashboard";
import Notifications from "./pages/user/Notifications";

function App() {
    return (
        <Routes>
            <Route path="/" element={<Login />} />
            <Route path="/signup" element={<SignUp />} />
            <Route path="/forgot-password" element={<ForgotPassword />} /> {/* Added route */}
            <Route path="/dashboard" element={<UserDashboard />} /> {/* User Dashboard */}
            <Route path="/notifications" element={<Notifications />} />
        </Routes>
    );
}

export default App;
