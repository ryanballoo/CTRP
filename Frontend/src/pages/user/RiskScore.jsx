import React, { useState, useEffect } from "react";
import Sidebar from "../../components/user/Sidebar";
import { riskService } from "../../services/riskService";
import { ShieldExclamationIcon, ClockIcon } from '@heroicons/react/24/outline';

function RiskScore() {
  const [riskData, setRiskData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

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