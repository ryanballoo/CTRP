import React, { useState, useEffect, useContext } from "react";
import {
  PieChart, Pie, Cell,
  BarChart, Bar, XAxis, YAxis, Tooltip,
  LineChart, Line, CartesianGrid
} from "recharts";
import { BookOpenIcon, ShieldExclamationIcon, ClockIcon, EyeIcon } from '@heroicons/react/24/outline';
import { AuthContext } from "../../context/AuthContext";
import { trainingModulesService } from "../../services/trainingModules";
import { riskService } from "../../services/riskService";
import api from "../../services/apiService";

const COLORS = ["#10B981", "#F59E0B", "#6B7280"];

function DashboardCharts() {
  const { user } = useContext(AuthContext);
  const [completionRate, setCompletionRate] = useState(0);
  const [isHovered, setIsHovered] = useState({ completion: false, modules: false, activity: false });
  const [pieData, setPieData] = useState([]);
  const [barData, setBarData] = useState([]);
  const [lineData, setLineData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [avgDailyMinutes, setAvgDailyMinutes] = useState(0);
  const [riskScore, setRiskScore] = useState(0);
  const [riskLevel, setRiskLevel] = useState('Low');

  useEffect(() => {
    if (user) {
      fetchUserData();
    }
  }, [user]);

  const fetchUserData = async () => {
    try {
      setLoading(true);
      const userId = user?.userID || user?.email || user?.id;
      console.log('Current user ID:', userId);
      console.log('User object:', user);
      
      // Fetch real module performance data
      const moduleResponse = await api.get('/api/analytics/module-performance/self/');
      console.log('Module performance response:', moduleResponse.data);
      
      if (moduleResponse.data.success) {
        const modules = moduleResponse.data.modules;
        console.log('Modules data:', modules);
        
        const completed = modules.filter(m => m.completed).length;
        const inProgress = modules.filter(m => m.latestQuiz && !m.completed).length;
        const notStarted = modules.length - completed - inProgress;
        
        console.log('Progress counts:', { completed, inProgress, notStarted, total: modules.length });
        
        const completionPercentage = modules.length > 0 ? (completed / modules.length) * 100 : 0;
        console.log('Completion percentage:', completionPercentage);
        setCompletionRate(Math.round(completionPercentage));
        
        setPieData([
          { name: "Completed", value: completed },
          { name: "In Progress", value: inProgress },
          { name: "Not Started", value: notStarted },
        ]);
        
        // Generate weekly completion data from real quiz dates
        const weeklyData = [];
        for (let i = 4; i >= 1; i--) {
          const weekStart = new Date();
          weekStart.setDate(weekStart.getDate() - (i * 7));
          const weekEnd = new Date(weekStart);
          weekEnd.setDate(weekEnd.getDate() + 6);
          
          const weekCompleted = modules.filter(m => {
            if (!m.latestQuiz || !m.latestQuiz.submittedAt) return false;
            const submittedDate = new Date(m.latestQuiz.submittedAt);
            return submittedDate >= weekStart && submittedDate <= weekEnd && m.latestQuiz.passed;
          }).length;
          
          weeklyData.push({
            name: `Week ${5-i}`,
            completed: weekCompleted,
            pending: Math.max(0, 2 - weekCompleted)
          });
        }
        setBarData(weeklyData);
      }
      
      // Fetch risk score data
      try {
        const riskResponse = await riskService.getMyRiskScore();
        if (riskResponse.success) {
          const score = riskResponse.risk_score || 0;
          setRiskScore(score);
          
          // Determine risk level based on score
          if (score >= 80) setRiskLevel('Critical');
          else if (score >= 60) setRiskLevel('High');
          else if (score >= 40) setRiskLevel('Medium');
          else setRiskLevel('Low');
        }
      } catch (error) {
        console.error('Failed to fetch risk score:', error);
        setRiskScore(0);
        setRiskLevel('Low');
      }
      
      // Fetch user-specific analytics data
      try {
        console.log('Fetching analytics for user:', userId);
        const response = await api.get('/api/analytics/user-analytics/');
        console.log('Analytics API response:', response.data);
        
        if (response.data && response.data.success && response.data.data && response.data.data.length > 0) {
          // Find analytics for current user
          const userAnalytics = response.data.data.find(analytics => 
            analytics.userID === userId
          ) || response.data.data[0];
          const avgMinutes = userAnalytics.avg_session_duration || 0;
          console.log('Average minutes:', avgMinutes);
          setAvgDailyMinutes(avgMinutes);
          
          if (avgMinutes > 0) {
            const activityData = [
              { name: "Mon", activity: Math.round(avgMinutes * 0.8) },
              { name: "Tue", activity: Math.round(avgMinutes * 1.2) },
              { name: "Wed", activity: Math.round(avgMinutes * 1.0) },
              { name: "Thu", activity: Math.round(avgMinutes * 0.9) },
              { name: "Fri", activity: Math.round(avgMinutes * 1.1) },
            ];
            console.log('Setting activity data:', activityData);
            setLineData(activityData);
          } else {
            console.log('No activity data - avgMinutes is 0');
            setLineData([]);
          }
        } else {
          console.log('No analytics data available');
          setLineData([]);
          setAvgDailyMinutes(0);
        }
      } catch (error) {
        console.error('Failed to fetch analytics data:', error);
        setLineData([]);
        setAvgDailyMinutes(0);
      }
      
    } catch (error) {
      console.error('Error fetching user data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleHover = (widget, state) => {
    setIsHovered(prev => ({ ...prev, [widget]: state }));
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      {/* Completion Rate Widget */}
      <div 
        className={`
          bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20
          transform transition-all duration-300 ease-in-out cursor-pointer
          ${isHovered.completion ? 'scale-105 shadow-2xl' : 'shadow-lg'}
        `}
        onMouseEnter={() => handleHover('completion', true)}
        onMouseLeave={() => handleHover('completion', false)}
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-lg bg-white bg-opacity-20">
              <BookOpenIcon className="w-6 h-6 text-green-200" />
            </div>
            <h4 className="text-lg font-semibold text-white">Completion Rate</h4>
          </div>
          <EyeIcon className="w-5 h-5 text-gray-400" />
        </div>
        
        <div className="flex justify-center mb-4">
          <PieChart width={200} height={200}>
            <Pie
              data={pieData}
              cx={100}
              cy={100}
              labelLine={false}
              outerRadius={80}
              dataKey="value"
            >
              {pieData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index]} />
              ))}
            </Pie>
          </PieChart>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-3">
          <div className="text-3xl font-bold text-white text-center">{completionRate}%</div>
          <div className="text-sm text-gray-300 text-center">Overall Progress</div>
        </div>
      </div>

      {/* Risk Score Widget */}
      <div 
        className={`
          bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20
          transform transition-all duration-300 ease-in-out cursor-pointer
          ${isHovered.modules ? 'scale-105 shadow-2xl' : 'shadow-lg'}
        `}
        onMouseEnter={() => handleHover('modules', true)}
        onMouseLeave={() => handleHover('modules', false)}
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-lg bg-white bg-opacity-20">
              <ShieldExclamationIcon className={`w-6 h-6 ${
                riskLevel === 'Critical' ? 'text-red-400' :
                riskLevel === 'High' ? 'text-orange-400' :
                riskLevel === 'Medium' ? 'text-yellow-400' : 'text-green-400'
              }`} />
            </div>
            <h4 className="text-lg font-semibold text-white">Risk Score</h4>
          </div>
          <EyeIcon className="w-5 h-5 text-gray-400" />
        </div>
        
        <div className="mb-4 flex items-center justify-center h-[180px]">
          <div className="relative">
            {/* Risk Score Circle */}
            <div className="w-32 h-32 rounded-full relative flex items-center justify-center">
              {/* Background Circle */}
              <div className="absolute inset-0 rounded-full border-8 border-gray-600"></div>
              
              {/* Progress Circle */}
              <div 
                className={`absolute inset-0 rounded-full border-8 border-transparent ${
                  riskLevel === 'Critical' ? 'border-t-red-500 border-r-red-500' :
                  riskLevel === 'High' ? 'border-t-orange-500 border-r-orange-500' :
                  riskLevel === 'Medium' ? 'border-t-yellow-500 border-r-yellow-500' : 'border-t-green-500 border-r-green-500'
                }`}
                style={{
                  transform: `rotate(${(riskScore / 100) * 360}deg)`,
                  transition: 'transform 1s ease-in-out'
                }}
              ></div>
              
              {/* Center Content */}
              <div className="absolute inset-4 rounded-full bg-gradient-to-br from-gray-700 to-gray-800 flex flex-col items-center justify-center">
                <div className={`text-2xl font-bold ${
                  riskLevel === 'Critical' ? 'text-red-400' :
                  riskLevel === 'High' ? 'text-orange-400' :
                  riskLevel === 'Medium' ? 'text-yellow-400' : 'text-green-400'
                }`}>
                  {riskScore}
                </div>
                <div className="text-xs text-gray-400">/ 100</div>
              </div>
            </div>
          </div>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-3">
          <div className="text-center">
            <div className={`text-lg font-semibold ${
              riskLevel === 'Critical' ? 'text-red-400' :
              riskLevel === 'High' ? 'text-orange-400' :
              riskLevel === 'Medium' ? 'text-yellow-400' : 'text-green-400'
            }`}>
              {riskLevel} Risk
            </div>
            <div className="text-sm text-gray-300">Security Level</div>
          </div>
        </div>
      </div>

      {/* Weekly Activity Widget */}
      <div 
        className={`
          bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20
          transform transition-all duration-300 ease-in-out cursor-pointer
          ${isHovered.activity ? 'scale-105 shadow-2xl' : 'shadow-lg'}
        `}
        onMouseEnter={() => handleHover('activity', true)}
        onMouseLeave={() => handleHover('activity', false)}
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-lg bg-white bg-opacity-20">
              <ClockIcon className="w-6 h-6 text-green-200" />
            </div>
            <h4 className="text-lg font-semibold text-white">Weekly Activity</h4>
          </div>
          <EyeIcon className="w-5 h-5 text-gray-400" />
        </div>
        
        <div className="mb-4 flex items-center justify-center h-[180px]">
          <div className="relative">
            {/* Clock Circle */}
            <div className="w-32 h-32 rounded-full border-4 border-gray-600 relative flex items-center justify-center">
              {/* Clock Face */}
              <div className="absolute inset-2 rounded-full bg-gradient-to-br from-gray-700 to-gray-800 flex items-center justify-center">
                <ClockIcon className="w-8 h-8 text-green-400" />
              </div>
              
              {/* Hour Markers */}
              {[...Array(12)].map((_, i) => (
                <div
                  key={i}
                  className="absolute w-0.5 h-3 bg-gray-400"
                  style={{
                    top: '4px',
                    left: '50%',
                    transformOrigin: '50% 60px',
                    transform: `translateX(-50%) rotate(${i * 30}deg)`
                  }}
                />
              ))}
              
              {/* Clock Hands */}
              <div
                className="absolute w-0.5 h-8 bg-green-400 rounded-full"
                style={{
                  bottom: '50%',
                  left: '50%',
                  transformOrigin: '50% 100%',
                  transform: `translateX(-50%) rotate(${(avgDailyMinutes * 6) % 360}deg)`
                }}
              />
            </div>
            
            {/* Time Display */}
            <div className="text-center mt-4">
              <div className="text-lg font-semibold text-green-400">
                {Math.floor(avgDailyMinutes)}m {Math.round((avgDailyMinutes % 1) * 60)}s
              </div>
              <div className="text-xs text-gray-400">Avg Session</div>
            </div>
          </div>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-3">
          <div className="text-3xl font-bold text-white text-center">{Math.round(avgDailyMinutes)}</div>
          <div className="text-sm text-gray-300 text-center">Avg. Daily Minutes</div>
        </div>
      </div>
    </div>
  );
}

export default DashboardCharts;
