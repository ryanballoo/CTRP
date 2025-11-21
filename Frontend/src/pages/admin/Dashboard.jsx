import React, { useState } from "react";
import AdminLayout from "../../components/layout/AdminLayout";
import UserProgressWidget from "../../components/admin/widgets/UserProgressWidget";
import RiskScoresWidget from "../../components/admin/widgets/RiskScoresWidget";
import PhishingManagementWidget from "../../components/admin/widgets/PhishingManagementWidget";
<<<<<<< Updated upstream
<<<<<<< Updated upstream

import UserAnalyticsWidget from "../../components/admin/widgets/UserAnalyticsWidget";

=======
import UserAnalyticsWidget from "../../components/admin/widgets/UserAnalyticsWidget";
>>>>>>> Stashed changes
=======
import UserAnalyticsWidget from "../../components/admin/widgets/UserAnalyticsWidget";
>>>>>>> Stashed changes
import EnhancedMetricsCard from "../../components/admin/widgets/EnhancedMetricsCard";
import EnhancedActionCard from "../../components/admin/widgets/EnhancedActionCard";
import PhishingGenerationModal from "../../components/admin/modals/PhishingGenerationModal";
import PerformanceModal from "../../components/admin/modals/PerformanceModal";
import UserProgressModal from "../../components/admin/modals/UserProgressModal";
import AlertDetailsModal from "../../components/admin/modals/AlertDetailsModal";
import RiskAnalysisModal from "../../components/admin/modals/RiskAnalysisModal";
<<<<<<< Updated upstream
<<<<<<< Updated upstream

import SimulationAnalyticsModal from "../../components/admin/modals/SimulationAnalyticsModal";
import EnhancedSystemAlertsWidget from "../../components/admin/widgets/EnhancedSystemAlertsWidget";


=======
import UserAnalyticsModal from "../../components/admin/modals/UserAnalyticsModal";
>>>>>>> Stashed changes
=======
import UserAnalyticsModal from "../../components/admin/modals/UserAnalyticsModal";
>>>>>>> Stashed changes
import RefreshControl from "../../components/admin/controls/RefreshControl";
import { useDashboardData } from "../../hooks/useDashboardData";
import { 
  UsersIcon, 
  ExclamationTriangleIcon, 
  ShieldExclamationIcon 
} from '@heroicons/react/24/outline';

function AdminDashboard() {
  const { 
    data, 
    loading, 
    error, 
    refresh, 
    lastUpdated,
    autoRefresh,
    toggleAutoRefresh,
    refreshInterval,
    setRefreshInterval
  } = useDashboardData();
  const [loadingStates, setLoadingStates] = useState({
    simulation: false,
    performance: false,
    history: false
  });

  const [showSimulationModal, setShowSimulationModal] = useState(false);
  const [showPerformanceModal, setShowPerformanceModal] = useState(false);
  const [showUserProgressModal, setShowUserProgressModal] = useState(false);
  const [showAlertDetailsModal, setShowAlertDetailsModal] = useState(false);
  const [showRiskAnalysisModal, setShowRiskAnalysisModal] = useState(false);
  const [showUserAnalyticsModal, setShowUserAnalyticsModal] = useState(false);
  const [analyticsData, setAnalyticsData] = useState(null);
  const [showSimulationAnalyticsModal, setShowSimulationAnalyticsModal] = useState(false);

  // Widget drill-down handlers
  const handleUserProgressDetails = (data) => {
    setShowUserProgressModal(true);
  };

  const handleAlertDetails = (data) => {
    setShowAlertDetailsModal(true);
  };

  const handleEmployeeAnalytics = (data) => {
    console.log('🎯 [Dashboard] Simulation Analytics button clicked with data:', data);
    setShowSimulationAnalyticsModal(true);
    console.log('🎯 [Dashboard] Modal state set to true');
  };

  const handleRiskDetails = (data) => {
    setShowRiskAnalysisModal(true);
  };

  const handleAnalyticsDetails = (data) => {
    setAnalyticsData(data);
    setShowUserAnalyticsModal(true);
  };

  const handleAction = (action) => {
    if (action === 'simulation') {
      setShowSimulationModal(true);
      return;
    }

    if (action === 'performance') {
      setShowPerformanceModal(true);
      return;
    }

    setLoadingStates(prev => ({ ...prev, [action]: true }));
    
    // Simulate API call
    setTimeout(() => {
      setLoadingStates(prev => ({ ...prev, [action]: false }));
      alert(`${action} action completed!`);
    }, 2000);
  };

  const handleSimulationLaunch = (simulationData) => {
    console.log('Launching simulation:', simulationData);
    alert(`Simulation launched successfully!\nType: ${simulationData.simulationType}\nTarget: ${simulationData.targetGroup}`);
  };
  return (
    <AdminLayout>
      <div className="max-w-7xl mx-auto">
        {/* Page Title and Controls */}
        <div className="mb-8 flex flex-col sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white">Admin Dashboard</h1>
            <p className="text-gray-400 mt-2">Monitor system performance and user activity</p>
            {error && (
              <div className="mt-2 text-red-400 text-sm">Error loading data: {error}</div>
            )}
          </div>
          <div className="mt-4 sm:mt-0">
            <RefreshControl
              onRefresh={refresh}
              loading={loading}
              lastUpdated={lastUpdated}
              autoRefresh={autoRefresh}
              onToggleAutoRefresh={toggleAutoRefresh}
              refreshInterval={refreshInterval}
              onIntervalChange={setRefreshInterval}
            />
          </div>
        </div>

        {/* Top Row: Main Widgets (User Progress, System Alerts, Risk Scores, AI Phishing) */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
          <UserProgressWidget 
            data={data} 
            loading={loading} 
            onViewDetails={handleUserProgressDetails}
          />
          <EnhancedSystemAlertsWidget 
            data={data} 
            loading={loading} 
            onViewDetails={handleAlertDetails}
            onEmployeeAnalytics={handleEmployeeAnalytics}
          />
          <RiskScoresWidget 
            data={data} 
            loading={loading} 
            onViewDetails={handleRiskDetails}
          />
          <UserAnalyticsWidget 
            data={data} 
            loading={loading} 
            onViewDetails={handleAnalyticsDetails}
          />
        </div>

        {/* Second Row: Additional Widgets */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
          <PhishingManagementWidget />
        </div>





        {/* Highlighted Metrics Section */}
        <div className="mb-6">
          <h3 className="text-xl font-semibold text-white mb-6">Highlighted Metrics</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            
            <EnhancedMetricsCard
              title="Active Users"
              description="Number of users currently engaged in training modules."
              value={data?.metrics?.activeUsers || 247}
              icon={UsersIcon}
              color="blue"
              trend={{ direction: 'up', value: '+12%' }}
              onClick={() => console.log('Navigate to user details')}
            />

            <EnhancedMetricsCard
              title="Recent Alerts"
              description="Count of new alerts generated in the last 24 hours."
              value={data?.metrics?.recentAlerts || 8}
              icon={ExclamationTriangleIcon}
              color="red"
              trend={{ direction: 'down', value: '-15%' }}
              onClick={() => console.log('Navigate to alerts')}
            />

            <EnhancedMetricsCard
              title="Overall Risk"
              description="Current overall risk level based on user activities and alerts."
              value={data?.metrics?.overallRisk || "6.2"}
              icon={ShieldExclamationIcon}
              color="blue"
              trend={{ direction: 'down', value: '-0.3' }}
              onClick={() => console.log('Navigate to risk analysis')}
            />

          </div>
        </div>

        {/* Threat Simulation Section */}
        <div className="mb-6">
          <h3 className="text-xl font-semibold text-white mb-6">Threat Simulation</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            
            <EnhancedActionCard
              title="Launch New Simulation"
              description="Initiate simulations to test user responses and gather analytics for departments."
              buttonText="Launch Simulation"
              color="blue"
              isLoading={loadingStates.simulation}
              onClick={() => handleAction('simulation')}
            />

            <EnhancedActionCard
              title="Department Performance"
              description="Evaluate the simulation results to see how departments are performing."
              buttonText="View Performance"
              color="green"
              isLoading={loadingStates.performance}
              onClick={() => handleAction('performance')}
            />

            <EnhancedActionCard
              title="Simulation History"
              description="Review past simulations and analyse user responses to improve strategies."
              buttonText="View History"
              color="purple"
              isLoading={loadingStates.history}
              onClick={() => handleAction('history')}
            />

          </div>
        </div>
      </div>

      {/* Modals */}
      <PhishingGenerationModal
        isOpen={showSimulationModal}
        onClose={() => setShowSimulationModal(false)}
        onLaunch={handleSimulationLaunch}
      />
      
      <PerformanceModal
        isOpen={showPerformanceModal}
        onClose={() => setShowPerformanceModal(false)}
      />

      <UserProgressModal
        isOpen={showUserProgressModal}
        onClose={() => setShowUserProgressModal(false)}
        data={data}
      />

      <AlertDetailsModal
        isOpen={showAlertDetailsModal}
        onClose={() => setShowAlertDetailsModal(false)}
        data={data}
      />

      <RiskAnalysisModal
        isOpen={showRiskAnalysisModal}
        onClose={() => setShowRiskAnalysisModal(false)}
      />

      <SimulationAnalyticsModal
        isOpen={showSimulationAnalyticsModal}
        onClose={() => setShowSimulationAnalyticsModal(false)}
        data={data}
      />
      <UserAnalyticsModal
        isOpen={showUserAnalyticsModal}
        onClose={() => setShowUserAnalyticsModal(false)}
        data={analyticsData}
      />
    </AdminLayout>
  );
}

export default AdminDashboard;