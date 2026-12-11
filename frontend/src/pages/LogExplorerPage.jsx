import { useState } from 'react';
import { SeverityBadge } from '../components/common/SeverityBadge';
import { api } from '../services/api';
import { formatDate } from '../utils/formatters';

export function LogExplorerPage({
  activeProjectId,
  isDemo,
  onUploadComplete,
  onStartInvestigation,
}) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [uploadResult, setUploadResult] = useState(null);
  const [events, setEvents] = useState([]);
  const [onlySuspicious, setOnlySuspicious] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!selectedFile) return;
    if (!activeProjectId) {
      setError('Please select or create a project first.');
      return;
    }

    setError('');
    setUploading(true);
    try {
      if (isDemo) {
        const text = await selectedFile.text();
        const lines = text.split(/\r?\n/).filter(Boolean);
        const demoEvents = lines.slice(0, 25).map((line, idx) => ({
          id: `demo-ev-${idx}`,
          timestamp: new Date().toISOString(),
          source_ip: line.match(/\b(?:\d{1,3}\.){3}\d{1,3}\b/)?.[0] || '185.220.101.4',
          username: 'admin',
          event_type: line.toLowerCase().includes('fail') ? 'auth_failure' : 'system_event',
          is_suspicious: line.toLowerCase().includes('fail') || idx < 5,
          detection_rule: line.toLowerCase().includes('fail') ? 'RULE-AUTH-001' : null,
        }));
        const demoRes = {
          file_id: `demo-file-${Date.now()}`,
          filename: selectedFile.name,
          total_events: demoEvents.length,
          suspicious_events: demoEvents.filter((ev) => ev.is_suspicious).length,
          findings: [
            {
              rule_id: 'RULE-AUTH-001',
              rule_name: 'Repeated Failed Authentication Attempts',
              severity: 'high',
              confidence: 0.85,
              description: `Simulated detection on ${selectedFile.name}`,
            },
          ],
          created_incident_ids: ['demo-inc-1'],
        };
        setUploadResult(demoRes);
        setEvents(demoEvents);
        onUploadComplete(demoRes);
      } else {
        const res = await api.uploadLog(activeProjectId, selectedFile);
        setUploadResult(res);
        const parsed = await api.getParsedLog(res.file_id);
        setEvents(parsed.events || []);
        onUploadComplete(res);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  };

  const filteredEvents = events.filter((ev) => {
    if (onlySuspicious && !ev.is_suspicious) return false;
    if (!searchTerm.trim()) return true;
    const blob = `${ev.source_ip || ''} ${ev.username || ''} ${ev.event_type || ''} ${ev.detection_rule || ''}`.toLowerCase();
    return blob.includes(searchTerm.toLowerCase());
  });

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Log Ingestion & Explorer</h1>
          <p className="page-subtitle">Upload CSV, JSON, or TXT security logs for deterministic parsing and rule detection.</p>
        </div>
      </div>

      {error ? <div className="alert alert-error">{error}</div> : null}

      <div className="card" style={{ marginBottom: 20 }}>
        <h3 className="card-title">Upload Security Log File</h3>
        <form onSubmit={handleUpload} style={{ display: 'flex', gap: 12, alignItems: 'center', flexWrap: 'wrap' }}>
          <input
            type="file"
            accept=".csv,.json,.txt"
            className="input"
            style={{ maxWidth: 360 }}
            onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
          />
          <button type="submit" className="btn btn-primary" disabled={!selectedFile || uploading}>
            {uploading ? 'Parsing & Analyzing...' : 'Upload & Analyze'}
          </button>
        </form>
      </div>

      {uploadResult ? (
        <div className="card" style={{ marginBottom: 20 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
            <div>
              <h3 className="card-title" style={{ marginBottom: 4 }}>
                Analysis Summary: {uploadResult.filename}
              </h3>
              <span style={{ color: 'var(--text-secondary)', fontSize: '0.88rem' }}>
                Parsed {uploadResult.total_events} events • {uploadResult.suspicious_events} suspicious •{' '}
                {uploadResult.findings?.length || 0} rule finding(s)
              </span>
            </div>
            {uploadResult.created_incident_ids?.[0] ? (
              <button
                type="button"
                className="btn btn-primary btn-sm"
                onClick={() => onStartInvestigation(uploadResult.created_incident_ids[0])}
              >
                Start AI Investigation
              </button>
            ) : null}
          </div>

          {uploadResult.findings?.length ? (
            <div style={{ marginTop: 14, display: 'flex', flexDirection: 'column', gap: 8 }}>
              {uploadResult.findings.map((f) => (
                <div
                  key={f.rule_id}
                  style={{
                    padding: 12,
                    borderRadius: 8,
                    border: '1px solid var(--border)',
                    background: 'var(--bg-secondary)',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    gap: 12,
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 600 }}>
                      <span className="mono">{f.rule_id}</span> — {f.rule_name}
                    </div>
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginTop: 2 }}>
                      {f.description}
                    </div>
                  </div>
                  <SeverityBadge severity={f.severity} />
                </div>
              ))}
            </div>
          ) : null}
        </div>
      ) : null}

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14, gap: 12, flexWrap: 'wrap' }}>
          <h3 className="card-title" style={{ margin: 0 }}>
            Parsed Security Events ({filteredEvents.length})
          </h3>
          <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
            <input
              type="text"
              className="input"
              style={{ width: 220 }}
              placeholder="Filter IP, user, rule..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.85rem', cursor: 'pointer' }}>
              <input
                type="checkbox"
                checked={onlySuspicious}
                onChange={(e) => setOnlySuspicious(e.target.checked)}
              />
              Suspicious only
            </label>
          </div>
        </div>

        {filteredEvents.length === 0 ? (
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
            No parsed events to display. Upload a log file above.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Source IP</th>
                  <th>Username</th>
                  <th>Event Type</th>
                  <th>Rule</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {filteredEvents.map((ev, idx) => (
                  <tr key={ev.id || idx}>
                    <td style={{ color: 'var(--text-secondary)' }}>{formatDate(ev.timestamp)}</td>
                    <td className="mono">{ev.source_ip || '—'}</td>
                    <td className="mono">{ev.username || '—'}</td>
                    <td>{ev.event_type}</td>
                    <td className="mono">{ev.detection_rule || '—'}</td>
                    <td>
                      {ev.is_suspicious ? (
                        <span className="badge badge-high">Suspicious</span>
                      ) : (
                        <span className="badge badge-info">Normal</span>
                      )}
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
