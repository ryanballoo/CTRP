import { Routes, Route} from "react-router-dom";
import Login from "./pages/Login";
import SignUp from "./pages/SignUp";
import ForgotPassword from "./pages/ForgotPassword";
import UserDashboard from "./pages/UserDashboard";
import TrainingModules from "./pages/TrainingModules";
import RiskScore from "./pages/RiskScore";
import Alerts from "./pages/Alerts";
import Settings from "./pages/Settings";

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