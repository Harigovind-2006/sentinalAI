import { SeverityBadge } from '../components/common/SeverityBadge';
import { StatCard } from '../components/common/StatCard';
import { formatConfidence, formatDate } from '../utils/formatters';

export function DashboardPage({
  activeProject,
  incidents,
  uploadStats,
  onNavigate,
  onSelectIncident,
}) {
  const counts = incidents.reduce(
    (acc, inc) => {
      const sev = (inc.severity || 'medium').toLowerCase();
      acc[sev] = (acc[sev] || 0) + 1;
      return acc;
    },
    { critical: 0, high: 0, medium: 0, low: 0 }
  );

  const totalIncidents = incidents.length || 1;
  const bars = [
    { label: 'Critical', count: counts.critical, color: 'var(--critical)' },
    { label: 'High', count: counts.high, color: 'var(--high)' },
    { label: 'Medium', count: counts.medium, color: 'var(--medium)' },
    { label: 'Low', count: counts.low, color: 'var(--low)' },
  ];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Security Operations Dashboard</h1>
          <p className="page-subtitle">
            {activeProject
              ? `Monitoring project: ${activeProject.name}`
              : 'Create or select a project in Settings to begin.'}
          </p>
        </div>
        <button type="button" className="btn btn-primary" onClick={() => onNavigate('logs')}>
          Upload Security Logs
        </button>
      </div>

      <div className="grid-4">
        <StatCard
          label="Total Events Processed"
          value={uploadStats.totalEvents}
          subtitle="Across uploaded log files"
        />
        <StatCard
          label="Suspicious Activities"
          value={uploadStats.suspiciousEvents}
          subtitle="Flagged by deterministic rules"
        />
        <StatCard
          label="Open Incidents"
          value={incidents.filter((i) => i.status === 'open' || i.status === 'investigating').length}
          subtitle={`${incidents.length} total incidents`}
        />
        <StatCard
          label="High / Critical"
          value={counts.critical + counts.high}
          subtitle="Requires analyst review"
        />
      </div>

      <div className="grid-2">
        <div className="card">
          <h3 className="card-title">Incident Severity Distribution</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {bars.map((bar) => {
              const pct = incidents.length ? Math.round((bar.count / totalIncidents) * 100) : 0;
              return (
                <div key={bar.label}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem', marginBottom: 4 }}>
                    <span>{bar.label}</span>
                    <span className="mono">
                      {bar.count} ({pct}%)
                    </span>
                  </div>
                  <div style={{ height: 8, background: 'var(--bg-primary)', borderRadius: 999, overflow: 'hidden' }}>
                    <div style={{ width: `${pct}%`, height: '100%', background: bar.color }} />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="card">
          <h3 className="card-title">Quick Investigation Workflow</h3>
          <ol style={{ margin: 0, paddingLeft: 18, color: 'var(--text-secondary)', lineHeight: 1.7, fontSize: '0.9rem' }}>
            <li>Upload CSV, JSON, or TXT security logs in <strong>Log Explorer</strong>.</li>
            <li>Review deterministic rule matches and suspicious event indicators.</li>
            <li>Launch a 6-agent <strong>LangGraph Investigation</strong> enriched with MITRE/NIST RAG.</li>
            <li>Inspect evidence, update status, and export PDF reports.</li>
          </ol>
        </div>
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <h3 className="card-title" style={{ margin: 0 }}>
            Recent Incidents
          </h3>
          <button type="button" className="btn btn-sm" onClick={() => onNavigate('incidents')}>
            View All
          </button>
        </div>

        {incidents.length === 0 ? (
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
            No incidents recorded yet. Upload a log file to detect suspicious activity.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Incident</th>
                  <th>Severity</th>
                  <th>Confidence</th>
                  <th>Status</th>
                  <th>Detected</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {incidents.slice(0, 6).map((inc) => (
                  <tr key={inc.id}>
                    <td>{inc.title}</td>
                    <td>
                      <SeverityBadge severity={inc.severity} />
                    </td>
                    <td className="mono">{formatConfidence(inc.confidence)}</td>
                    <td>{inc.status}</td>
                    <td style={{ color: 'var(--text-secondary)' }}>{formatDate(inc.created_at)}</td>
                    <td>
                      <button
                        type="button"
                        className="btn btn-sm"
                        onClick={() => {
                          onSelectIncident(inc.id);
                          onNavigate('incidents');
                        }}
                      >
                        Inspect
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
