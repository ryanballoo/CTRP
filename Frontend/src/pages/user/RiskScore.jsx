import React, { useState, useEffect, useMemo } from "react";
import Sidebar from "../../components/user/Sidebar";
import NotificationWrapper from "../../components/common/NotificationWrapper";
import { riskService } from "../../services/riskService";
import { ShieldExclamationIcon, ClockIcon, ChartBarIcon } from '@heroicons/react/24/outline';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

function RiskScore() {
  const [riskData, setRiskData] = useState(null);
  const [trendData, setTrendData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [trendLoading, setTrendLoading] = useState(false);
  const [error, setError] = useState(null);
  const [, setTrendError] = useState(null);
  const [trendPeriod, setTrendPeriod] = useState('6'); // 3, 6, or 12 months

  useEffect(() => {
    fetchRiskScore();
  }, []);

  useEffect(() => {
    if (riskData) {
      fetchRiskTrends();
    }
  }, [trendPeriod, riskData]); // eslint-disable-line react-hooks/exhaustive-deps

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

  const fetchRiskTrends = async () => {
    try {
      setTrendLoading(true);
      setTrendError(null);
      const response = await riskService.getMyRiskTrends(parseInt(trendPeriod));
      setTrendData(response);
    } catch (err) {
      console.warn('Risk trends not available');
      setTrendError('Historical data not available');
      setTrendData(null);
    } finally {
      setTrendLoading(false);
    }
  };



  // Process trend data for chart display
  const riskTrends = useMemo(() => {
    if (trendData?.trends && trendData.trends.length > 0) {
      return trendData.trends.map(item => ({
        month: item.month || new Date(item.date).toLocaleDateString('en-US', { month: 'short' }),
        riskScore: item.risk_score || 0
      }));
    }
    
    // If no historical data but we have current risk score, show current month
    if (riskData?.current_risk?.risk_score !== undefined) {
      const currentMonth = new Date().toLocaleDateString('en-US', { month: 'short' });
      return [{
        month: currentMonth,
        riskScore: riskData.current_risk.risk_score
      }];
    }
    
    return [];
  }, [trendData, riskData]);

  const getRiskLevel = (score) => {
    if (score >= 70) return 'HIGH';
    if (score >= 40) return 'MEDIUM';
    return 'LOW';
  };

  const getRiskColor = (score) => {
    const level = getRiskLevel(score);
    switch (level) {
      case 'HIGH': return 'text-red-400';
      case 'MEDIUM': return 'text-yellow-400';
      case 'LOW': return 'text-green-400';
      default: return 'text-gray-400';
    }
  };

  const getRiskBgColor = (score) => {
    const level = getRiskLevel(score);
    switch (level) {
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
      <div className="flex min-h-screen bg-[#0a0f1c]">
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
      <div className="flex min-h-screen bg-[#0a0f1c]">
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
    <div className="flex min-h-screen bg-[#0a0f1c]">
      <Sidebar />
      <NotificationWrapper />
      <div className="flex-1 p-6 ml-64">
        <div className="max-w-7xl mx-auto pb-8">
          <h1 className="text-3xl font-bold text-white mb-6">Your Risk Score</h1>
          
          {!hasRiskData ? (
            <div className="bg-gradient-to-r from-slate-900 to-slate-950 p-8 rounded-lg border border-slate-600/20 shadow-lg text-center">
              <ShieldExclamationIcon className="w-16 h-16 text-gray-500 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-gray-300 mb-2">No Risk Assessment Available</h3>
              <p className="text-gray-400">
                You haven't completed any security assessments yet. Complete training modules or simulations to get your risk score.
              </p>
            </div>
          ) : (
            <div className="space-y-6">
              {/* Current Risk Score Card */}
              <div className={`p-6 rounded-lg border-2 ${getRiskBgColor(currentRisk.risk_score)}`}>
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="text-2xl font-bold text-white mb-2">Current Risk Level</h2>
                    <div className="flex items-center space-x-4">
                      <span className={`text-4xl font-bold ${getRiskColor(currentRisk.risk_score)}`}>
                        {currentRisk.risk_score}/100
                      </span>
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${getRiskColor(currentRisk.risk_score)} border border-current`}>
                        {getRiskLevel(currentRisk.risk_score)} RISK
                      </span>
                    </div>
                  </div>
                  <ShieldExclamationIcon className={`w-16 h-16 ${getRiskColor(currentRisk.risk_score)}`} />
                </div>
                <div className="mt-4 flex items-center text-gray-400">
                  <ClockIcon className="w-4 h-4 mr-2" />
                  <span>Last assessed: {formatDate(currentRisk.last_assessment)}</span>
                </div>
              </div>

              {/* Risk Trend Chart */}
              <div className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center space-x-2">
                    <ChartBarIcon className="w-5 h-5 text-blue-400" />
                    <h3 className="text-lg font-semibold text-white">Risk Score History</h3>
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
                  {trendLoading ? (
                    <div className="flex items-center justify-center h-full">
                      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
                      <span className="ml-2 text-gray-400">Loading trends...</span>
                    </div>
                  ) : riskTrends.length > 0 ? (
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
                  ) : riskData?.current_risk?.risk_score !== undefined ? (
                    <div className="flex items-center justify-center h-full text-gray-400">
                      <div className="text-center">
                        <div className="text-6xl font-bold text-blue-400 mb-2">
                          {riskData.current_risk.risk_score}
                        </div>
                        <p className="text-lg text-white mb-1">Current Risk Score</p>
                        <p className="text-sm text-gray-500">Complete more assessments to see historical trends</p>
                      </div>
                    </div>
                  ) : (
                    <div className="flex items-center justify-center h-full text-gray-400">
                      <div className="text-center">
                        <ChartBarIcon className="w-12 h-12 mx-auto mb-2 text-gray-500" />
                        <p>No risk data available</p>
                        <p className="text-sm text-gray-500 mt-1">Complete a security assessment to see your risk score</p>
                      </div>
                    </div>
                  )}
                </div>
                {riskTrends.length > 0 ? (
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
                ) : riskData?.current_risk?.risk_score !== undefined ? (
                  <div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="text-center">
                      <div className="text-lg font-bold text-gray-400">N/A</div>
                      <div className="text-gray-400 text-sm">Monthly Change</div>
                    </div>
                    <div className="text-center">
                      <div className="text-lg font-bold text-blue-400">
                        {riskData.current_risk.risk_score}/100
                      </div>
                      <div className="text-gray-400 text-sm">Current Score</div>
                    </div>
                    <div className="text-center">
                      <div className="text-lg font-bold text-gray-400">N/A</div>
                      <div className="text-gray-400 text-sm">Historical High</div>
                    </div>
                  </div>
                ) : (
                  <div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div className="text-center">
                      <div className="text-lg font-bold text-gray-400">N/A</div>
                      <div className="text-gray-400 text-sm">Monthly Change</div>
                    </div>
                    <div className="text-center">
                      <div className="text-lg font-bold text-gray-400">N/A</div>
                      <div className="text-gray-400 text-sm">Current Score</div>
                    </div>
                    <div className="text-center">
                      <div className="text-lg font-bold text-gray-400">N/A</div>
                      <div className="text-gray-400 text-sm">Historical High</div>
                    </div>
                  </div>
                )}
              </div>

              {/* Assessment Summary */}
              <div className="bg-gradient-to-r from-slate-900 to-slate-950 p-6 rounded-lg border border-slate-600/20">
                <h3 className="text-lg font-semibold text-white mb-4">Assessment Summary</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-400">
                      {riskData?.total_assessments !== undefined && riskData.total_assessments <= 10 ? 
                        riskData.total_assessments : 
                        (hasRiskData ? 1 : 'N/A')}
                    </div>
                    <div className="text-gray-400 text-sm">Total Assessments</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-purple-400">{currentRisk?.department || 'N/A'}</div>
                    <div className="text-gray-400 text-sm">Department</div>
                  </div>
                  <div className="text-center">
                    <div className={`text-2xl font-bold ${currentRisk?.risk_score !== undefined ? getRiskColor(currentRisk.risk_score) : 'text-gray-400'}`}>
                      {currentRisk?.risk_score !== undefined ? getRiskLevel(currentRisk.risk_score) : 'N/A'}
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