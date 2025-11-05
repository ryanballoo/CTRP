import React, { useState, useEffect, useMemo } from "react";
import Sidebar from "../../components/user/Sidebar";
import { riskService } from "../../services/riskService";
import { ShieldExclamationIcon, ClockIcon, ChartBarIcon } from '@heroicons/react/24/outline';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

function RiskScore() {
  const [riskData, setRiskData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [trendPeriod, setTrendPeriod] = useState('6'); // 3, 6, or 12 months

  useEffect(() => {
    fetchRiskScore();
  }, []);

  const fetchRiskScore = async () => {
    try {
      setLoading(true);
      const response = await riskService.getMyRiskScore();
      setRiskData(response);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to load risk score data');
    } finally {
      setLoading(false);
    }
  };

  // Generate mock risk trends data with actual dates
  const riskTrends = useMemo(() => {
    const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const periodMonths = parseInt(trendPeriod);
    const currentDate = new Date();
    const months = [];
    
    // Generate actual months going backwards from current month
    for (let i = periodMonths - 1; i >= 0; i--) {
      const date = new Date(currentDate.getFullYear(), currentDate.getMonth() - i, 1);
      months.push(monthNames[date.getMonth()]);
    }
    
    // Generate realistic trend data based on current risk score
    const currentScore = riskData?.current_risk?.risk_score || 45;
    const baseScore = Math.max(20, Math.min(80, currentScore));
    
    return months.map((month, index) => {
      // Create a slight upward or downward trend with some randomness
      const trendFactor = (index - periodMonths / 2) * 2; // Creates a trend
      const randomVariation = (Math.random() - 0.5) * 10; // ±5 points variation
      const score = Math.max(15, Math.min(85, baseScore + trendFactor + randomVariation));
      
      return {
        month,
        riskScore: Math.round(score)
      };
    });
  }, [trendPeriod, riskData]);

  const getRiskColor = (level) => {
    switch (level?.toUpperCase()) {
      case 'HIGH': return 'text-red-400';
      case 'MEDIUM': return 'text-yellow-400';
      case 'LOW': return 'text-green-400';
      default: return 'text-gray-400';
    }
  };

  const getRiskBgColor = (level) => {
    switch (level?.toUpperCase()) {
      case 'HIGH': return 'bg-red-500/20 border-red-500';
      case 'MEDIUM': return 'bg-yellow-500/20 border-yellow-500';
      case 'LOW': return 'bg-green-500/20 border-green-500';
      default: return 'bg-gray-500/20 border-gray-500';
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'Never';
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  if (loading) {
    return (
      <div className="flex min-h-screen bg-[#111111]">
        <Sidebar />
        <div className="flex-1 p-6 ml-64">
          <div className="max-w-7xl mx-auto pb-8">
            <div className="flex items-center justify-center py-12">
              <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
                <p className="text-gray-400 mt-4">Loading your risk score...</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex min-h-screen bg-[#111111]">
        <Sidebar />
        <div className="flex-1 p-6 ml-64">
          <div className="max-w-7xl mx-auto pb-8">
            <h1 className="text-3xl font-bold text-white mb-6">Risk Score</h1>
            <div className="bg-red-900/20 border border-red-500 rounded-lg p-6">
              <p className="text-red-400">{error}</p>
              <button 
                onClick={fetchRiskScore}
                className="mt-4 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors"
              >
                Retry
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const currentRisk = riskData?.current_risk;
  const hasRiskData = currentRisk && currentRisk.risk_score !== undefined;

  return (
    <div className="flex min-h-screen bg-[#111111]">
      <Sidebar />
      <div className="flex-1 p-6 ml-64">
        <div className="max-w-7xl mx-auto pb-8">
          <h1 className="text-3xl font-bold text-white mb-6">Your Risk Score</h1>
          
          {!hasRiskData ? (
            <div className="bg-[#1a1a1a] p-8 rounded-lg shadow-lg text-center">
              <ShieldExclamationIcon className="w-16 h-16 text-gray-500 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-gray-300 mb-2">No Risk Assessment Available</h3>
              <p className="text-gray-400">
                You haven't completed any security assessments yet. Complete training modules or simulations to get your risk score.
              </p>
            </div>
          ) : (
            <div className="space-y-6">
              {/* Current Risk Score Card */}
              <div className={`p-6 rounded-lg border-2 ${getRiskBgColor(currentRisk.risk_level)}`}>
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="text-2xl font-bold text-white mb-2">Current Risk Level</h2>
                    <div className="flex items-center space-x-4">
                      <span className={`text-4xl font-bold ${getRiskColor(currentRisk.risk_level)}`}>
                        {Math.round(currentRisk.risk_score)}/100
                      </span>
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${getRiskColor(currentRisk.risk_level)} border border-current`}>
                        {currentRisk.risk_level} RISK
                      </span>
                    </div>
                  </div>
                  <ShieldExclamationIcon className={`w-16 h-16 ${getRiskColor(currentRisk.risk_level)}`} />
                </div>
                <div className="mt-4 flex items-center text-gray-400">
                  <ClockIcon className="w-4 h-4 mr-2" />
                  <span>Last assessed: {formatDate(currentRisk.last_assessment)}</span>
                </div>
              </div>

              {/* Risk Trend Chart */}
              <div className="bg-[#1a1a1a] p-6 rounded-lg">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center space-x-2">
                    <ChartBarIcon className="w-5 h-5 text-blue-400" />
                    <h3 className="text-lg font-semibold text-white">Your Risk Score Trends</h3>
                  </div>
                  <div className="flex space-x-2">
                    {['3', '6', '12'].map(period => (
                      <button
                        key={period}
                        onClick={() => setTrendPeriod(period)}
                        className={`px-3 py-1 text-sm rounded-md transition-colors ${
                          trendPeriod === period
                            ? 'bg-blue-600 text-white'
                            : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                        }`}
                      >
                        {period} months
                      </button>
                    ))}
                  </div>
                </div>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={riskTrends}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                      <XAxis dataKey="month" stroke="#9CA3AF" />
                      <YAxis stroke="#9CA3AF" domain={[0, 100]} />
                      <Tooltip 
                        contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                        labelStyle={{ color: '#F3F4F6' }}
                        formatter={(value) => [`${value}/100`, 'Risk Score']}
                      />
                      <Line 
                        type="monotone" 
                        dataKey="riskScore" 
                        stroke="#3B82F6" 
                        strokeWidth={3}
                        dot={{ fill: '#3B82F6', strokeWidth: 2, r: 4 }}
                        name="Risk Score" 
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
                <div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center">
                    <div className="text-lg font-bold text-blue-400">
                      {riskTrends.length > 1 ? 
                        (riskTrends[riskTrends.length - 1].riskScore > riskTrends[riskTrends.length - 2].riskScore ? '↑' : '↓') 
                        : '→'
                      }
                      {riskTrends.length > 1 ? 
                        Math.abs(riskTrends[riskTrends.length - 1].riskScore - riskTrends[riskTrends.length - 2].riskScore)
                        : 0
                      } pts
                    </div>
                    <div className="text-gray-400 text-sm">Monthly Change</div>
                  </div>
                  <div className="text-center">
                    <div className="text-lg font-bold text-green-400">
                      {Math.min(...riskTrends.map(d => d.riskScore))}/100
                    </div>
                    <div className="text-gray-400 text-sm">Lowest Score</div>
                  </div>
                  <div className="text-center">
                    <div className="text-lg font-bold text-red-400">
                      {Math.max(...riskTrends.map(d => d.riskScore))}/100
                    </div>
                    <div className="text-gray-400 text-sm">Highest Score</div>
                  </div>
                </div>
              </div>

              {/* Assessment Summary */}
              <div className="bg-[#1a1a1a] p-6 rounded-lg">
                <h3 className="text-lg font-semibold text-white mb-4">Assessment Summary</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-400">{riskData.total_assessments}</div>
                    <div className="text-gray-400 text-sm">Total Assessments</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-purple-400">{currentRisk.department || 'N/A'}</div>
                    <div className="text-gray-400 text-sm">Department</div>
                  </div>
                  <div className="text-center">
                    <div className={`text-2xl font-bold ${getRiskColor(currentRisk.risk_level)}`}>
                      {currentRisk.risk_level}
                    </div>
                    <div className="text-gray-400 text-sm">Current Level</div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default RiskScore;