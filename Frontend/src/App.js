import { Routes, Route} from "react-router-dom";
import Login from "./pages/auth/Login";
import SignUp from "./pages/auth/SignUp";
import ForgotPassword from "./pages/auth/ForgotPassword";
import UserDashboard from "./pages/user/Dashboard";
import TrainingModules from "./pages/user/TrainingModules";
import RiskScore from "./pages/user/RiskScore";
import Alerts from "./pages/user/Alerts";
import Settings from "./pages/user/Settings";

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
        </Routes>
    );
}

export default App;