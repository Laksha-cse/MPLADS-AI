import React, { useState } from 'react';
import { Sparkles } from 'lucide-react';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import HighestPriorityProjects from './pages/HighestPriorityProjects';
import RiskMonitoring from './pages/RiskMonitoring';
import AlertCenter from './pages/AlertCenter';
import WorkInvestigation from './pages/WorkInvestigation';
import GeographicAnalysis from './pages/GeographicAnalysis';
import SearchResults from './pages/SearchResults';
import Methodology from './pages/Methodology';
import AnalyseProject from './pages/AnalyseProject';
import PolicySimulator from './components/PolicySimulator';
import AuditCopilot from './components/AuditCopilot';

export default function App() {
  const [activePage, setActivePage] = useState('dashboard');
  const [selectedWorkId, setSelectedWorkId] = useState(null);
  const [selectedAlertId, setSelectedAlertId] = useState(null);
  const [globalSearchQuery, setGlobalSearchQuery] = useState('');
  const [isCopilotOpen, setIsCopilotOpen] = useState(false);

  const handleNavigateWork = (workId) => {
    setSelectedWorkId(workId);
    setActivePage('work');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleNavigateAlert = (alertId) => {
    setSelectedAlertId(alertId);
    setActivePage('alerts');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleGlobalSearch = (query) => {
    setGlobalSearchQuery(query);
    setActivePage('search');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <>
      <Layout
        activePage={activePage}
        setActivePage={setActivePage}
        onGlobalSearch={handleGlobalSearch}
        onOpenCopilot={() => setIsCopilotOpen(true)}
      >
        {activePage === 'dashboard' && (
          <Dashboard
            onNavigateWork={handleNavigateWork}
            onNavigateAlert={handleNavigateAlert}
            onNavigateTab={setActivePage}
          />
        )}

        {activePage === 'priority-projects' && (
          <HighestPriorityProjects
            onNavigateWork={handleNavigateWork}
          />
        )}

        {activePage === 'risk-monitoring' && (
          <RiskMonitoring
            onNavigateWork={handleNavigateWork}
          />
        )}

        {activePage === 'alerts' && (
          <AlertCenter
            onNavigateWork={handleNavigateWork}
            initialAlertId={selectedAlertId}
          />
        )}

        {activePage === 'work' && (
          <WorkInvestigation
            selectedWorkId={selectedWorkId}
            onNavigateAlert={handleNavigateAlert}
          />
        )}

        {activePage === 'geography' && (
          <GeographicAnalysis
            onSelectStateWorks={(state) => {
              setActivePage('risk-monitoring');
            }}
          />
        )}

        {activePage === 'simulator' && (
          <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
            <div className="page-header" style={{ marginBottom: '20px' }}>
              <h1 className="page-title">
                Regulatory Policy Sandbox &amp; Simulation Engine
              </h1>
              <p className="page-description">
                Model the downstream impact of administrative threshold adjustments across 25,041 projects nationwide.
              </p>
            </div>
            <PolicySimulator />
          </div>
        )}

        {activePage === 'search' && (
          <SearchResults
            initialQuery={globalSearchQuery}
            onNavigateWork={handleNavigateWork}
            onNavigateAlert={handleNavigateAlert}
          />
        )}

        {activePage === 'analyse-project' && <AnalyseProject />}

        {activePage === 'methodology' && (
          <Methodology />
        )}
      </Layout>

      {/* Interactive AI Audit Copilot Drawer (Triggered via Top Header) */}
      <AuditCopilot
        isOpen={isCopilotOpen}
        onClose={() => setIsCopilotOpen(false)}
        onNavigateWork={handleNavigateWork}
      />
    </>
  );
}

