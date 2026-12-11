const NAV_ITEMS = [
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'logs', label: 'Log Explorer' },
  { id: 'investigations', label: 'AI Investigation' },
  { id: 'incidents', label: 'Incidents' },
  { id: 'reports', label: 'Reports & RAG' },
  { id: 'settings', label: 'Settings' },
];

export function Layout({
  activePage,
  onNavigate,
  projects,
  activeProjectId,
  onSelectProject,
  user,
  onLogout,
  children,
}) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">S</div>
          <div>
            <div className="brand-title">SentinelAI</div>
            <div className="brand-sub">Threat Investigation SOC</div>
          </div>
        </div>

        <nav className="nav-list">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`nav-item ${activePage === item.id ? 'active' : ''}`}
              onClick={() => onNavigate(item.id)}
            >
              {item.label}
            </button>
          ))}
        </nav>

        <div style={{ borderTop: '1px solid var(--border)', paddingTop: 14, marginTop: 14 }}>
          <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: 8 }}>
            {user?.demo ? 'Demo Mode' : user?.email}
          </div>
          <button type="button" className="btn btn-sm" style={{ width: '100%' }} onClick={onLogout}>
            Sign Out
          </button>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <span style={{ fontSize: '0.83rem', color: 'var(--text-secondary)' }}>Active Project:</span>
            <select
              className="select"
              style={{ width: 240, padding: '6px 10px' }}
              value={activeProjectId || ''}
              onChange={(e) => onSelectProject(e.target.value)}
            >
              {projects.length === 0 ? (
                <option value="">No projects yet</option>
              ) : (
                projects.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name}
                  </option>
                ))
              )}
            </select>
          </div>
          <div style={{ fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
            {user?.demo ? 'Offline Preview Mode' : 'Connected'}
          </div>
        </header>

        <main className="content">{children}</main>
      </div>
    </div>
  );
}
