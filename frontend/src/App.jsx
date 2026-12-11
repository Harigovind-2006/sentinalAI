import { useEffect, useState } from 'react';
import { Layout } from './components/common/Layout';
import { AuthProvider } from './context/AuthContext';
import { useAuth } from './hooks/useAuth';
import { DashboardPage } from './pages/DashboardPage';
import { IncidentsPage } from './pages/IncidentsPage';
import { InvestigationPage } from './pages/InvestigationPage';
import { LogExplorerPage } from './pages/LogExplorerPage';
import { LoginPage } from './pages/LoginPage';
import { ReportsPage } from './pages/ReportsPage';
import { SettingsPage } from './pages/SettingsPage';
import { api } from './services/api';

const DEMO_PROJECTS = [
  { id: 'demo-proj-1', name: 'Production SSH & Auth Audit', description: 'Demo workspace' },
];

const DEMO_INCIDENTS = [
  {
    id: 'demo-inc-1',
    project_id: 'demo-proj-1',
    title: 'Multiple Failed Logins Followed by Successful Login',
    description: "User 'admin' experienced 5 failed login attempts followed by 1 successful login.",
    severity: 'high',
    confidence: 0.85,
    status: 'open',
    created_at: new Date().toISOString(),
  },
];

function SentinelWorkspace() {
  const { user, isDemo, logout } = useAuth();
  const [activePage, setActivePage] = useState('dashboard');
  const [projects, setProjects] = useState(() => (isDemo ? DEMO_PROJECTS : []));
  const [activeProjectId, setActiveProjectId] = useState(() => (isDemo ? DEMO_PROJECTS[0].id : ''));
  const [incidents, setIncidents] = useState(() => (isDemo ? DEMO_INCIDENTS : []));
  const [selectedIncidentId, setSelectedIncidentId] = useState(() => (isDemo ? DEMO_INCIDENTS[0].id : ''));
  const [activeInvestigationId, setActiveInvestigationId] = useState('');
  const [activeReportId, setActiveReportId] = useState('');
  const [uploadStats, setUploadStats] = useState(() =>
    isDemo ? { totalEvents: 6, suspiciousEvents: 6 } : { totalEvents: 0, suspiciousEvents: 0 }
  );

  useEffect(() => {
    if (isDemo) return;

    api
      .listProjects()
      .then((data) => {
        setProjects(data);
        if (data.length > 0) {
          setActiveProjectId((prev) => prev || data[0].id);
        }
      })
      .catch(() => {});
  }, [isDemo]);

  useEffect(() => {
    if (!activeProjectId || isDemo) return;
    api
      .listIncidents(activeProjectId)
      .then((data) => {
        setIncidents(data);
        if (data.length > 0 && !selectedIncidentId) {
          setSelectedIncidentId(data[0].id);
        }
      })
      .catch(() => {});
  }, [activeProjectId, isDemo, selectedIncidentId]);

  const activeProject = projects.find((p) => p.id === activeProjectId) || null;

  const handleCreateProject = async (name, description) => {
    if (isDemo) {
      const next = { id: `demo-proj-${Date.now()}`, name, description };
      setProjects((prev) => [next, ...prev]);
      setActiveProjectId(next.id);
      return;
    }
    const created = await api.createProject(name, description);
    setProjects((prev) => [created, ...prev]);
    setActiveProjectId(created.id);
  };

  const handleUploadComplete = (res) => {
    setUploadStats((prev) => ({
      totalEvents: prev.totalEvents + (res.total_events || 0),
      suspiciousEvents: prev.suspiciousEvents + (res.suspicious_events || 0),
    }));
    if (!isDemo && activeProjectId) {
      api.listIncidents(activeProjectId).then(setIncidents).catch(() => {});
    }
  };

  const handleStartInvestigationFromOtherPage = (incidentId) => {
    setSelectedIncidentId(incidentId);
    setActivePage('investigations');
  };

  const handleIncidentUpdated = (updated) => {
    setIncidents((prev) => prev.map((inc) => (inc.id === updated.id ? { ...inc, ...updated } : inc)));
  };

  return (
    <Layout
      activePage={activePage}
      onNavigate={setActivePage}
      projects={projects}
      activeProjectId={activeProjectId}
      onSelectProject={setActiveProjectId}
      user={user}
      onLogout={logout}
    >
      {activePage === 'dashboard' && (
        <DashboardPage
          activeProject={activeProject}
          incidents={incidents}
          uploadStats={uploadStats}
          onNavigate={setActivePage}
          onSelectIncident={setSelectedIncidentId}
        />
      )}
      {activePage === 'logs' && (
        <LogExplorerPage
          activeProjectId={activeProjectId}
          isDemo={isDemo}
          onUploadComplete={handleUploadComplete}
          onStartInvestigation={handleStartInvestigationFromOtherPage}
        />
      )}
      {activePage === 'investigations' && (
        <InvestigationPage
          activeProjectId={activeProjectId}
          incidents={incidents}
          selectedIncidentId={selectedIncidentId}
          activeInvestigationId={activeInvestigationId}
          isDemo={isDemo}
          onInvestigationStarted={setActiveInvestigationId}
          onViewReport={(reportId) => {
            setActiveReportId(reportId);
            setActivePage('reports');
          }}
        />
      )}
      {activePage === 'incidents' && (
        <IncidentsPage
          incidents={incidents}
          selectedIncidentId={selectedIncidentId}
          isDemo={isDemo}
          onSelectIncident={setSelectedIncidentId}
          onIncidentUpdated={handleIncidentUpdated}
          onInvestigate={handleStartInvestigationFromOtherPage}
        />
      )}
      {activePage === 'reports' && <ReportsPage activeReportId={activeReportId} isDemo={isDemo} />}
      {activePage === 'settings' && (
        <SettingsPage isDemo={isDemo} onCreateProject={handleCreateProject} />
      )}
    </Layout>
  );
}

function AppRouter() {
  const { user } = useAuth();
  if (!user) {
    return <LoginPage />;
  }
  return <SentinelWorkspace key={user.id} />;
}

export default function App() {
  return (
    <AuthProvider>
      <AppRouter />
    </AuthProvider>
  );
}
