import { useEffect, useState } from 'react';
import { SeverityBadge } from '../components/common/SeverityBadge';
import { api } from '../services/api';
import { formatConfidence, formatDate } from '../utils/formatters';

export function IncidentsPage({
  incidents,
  selectedIncidentId,
  isDemo,
  onSelectIncident,
  onIncidentUpdated,
  onInvestigate,
}) {
  const [detail, setDetail] = useState(null);
  const [statusFilter, setStatusFilter] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (!selectedIncidentId || isDemo) return;

    api
      .getIncident(selectedIncidentId)
      .then(setDetail)
      .catch((err) => setError(err.message));
  }, [selectedIncidentId, isDemo]);

  const demoIncident = isDemo ? incidents.find((i) => i.id === selectedIncidentId) : null;
  const activeDetail = isDemo
    ? demoIncident
      ? {
          ...demoIncident,
          evidence: [
            {
              id: 'ev-1',
              description: demoIncident.description,
              source_reference: 'auth_bruteforce.json (RULE-AUTH-002)',
            },
          ],
        }
      : null
    : selectedIncidentId
      ? detail
      : null;

  const handleStatusChange = async (incidentId, nextStatus) => {
    setError('');
    try {
      if (isDemo) {
        onIncidentUpdated({ id: incidentId, status: nextStatus });
      } else {
        const updated = await api.updateIncident(incidentId, { status: nextStatus });
        onIncidentUpdated(updated);
      }
    } catch (err) {
      setError(err.message);
    }
  };

  const visible = statusFilter
    ? incidents.filter((i) => i.status === statusFilter)
    : incidents;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Incident Management</h1>
          <p className="page-subtitle">Track detected incidents, review supporting evidence, and update triage status.</p>
        </div>
        <select
          className="select"
          style={{ width: 190 }}
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">All Statuses</option>
          <option value="open">Open</option>
          <option value="investigating">Investigating</option>
          <option value="resolved">Resolved</option>
          <option value="false_positive">False Positive</option>
        </select>
      </div>

      {error ? <div className="alert alert-error">{error}</div> : null}

      <div className="grid-2">
        <div className="card">
          <h3 className="card-title">Incidents ({visible.length})</h3>
          {visible.length === 0 ? (
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>No matching incidents found.</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Title</th>
                    <th>Severity</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {visible.map((inc) => (
                    <tr
                      key={inc.id}
                      style={{
                        cursor: 'pointer',
                        background: inc.id === selectedIncidentId ? 'var(--accent-soft)' : undefined,
                      }}
                      onClick={() => onSelectIncident(inc.id)}
                    >
                      <td>{inc.title}</td>
                      <td>
                        <SeverityBadge severity={inc.severity} />
                      </td>
                      <td>{inc.status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="card">
          <h3 className="card-title">Incident Details</h3>
          {activeDetail ? (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
                <SeverityBadge severity={activeDetail.severity} />
                <span className="mono" style={{ fontSize: '0.84rem', color: 'var(--text-secondary)' }}>
                  Confidence: {formatConfidence(activeDetail.confidence)}
                </span>
              </div>
              <h4 style={{ margin: '8px 0' }}>{activeDetail.title}</h4>
              <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: 14 }}>
                {activeDetail.description}
              </p>

              <div className="form-group">
                <label className="form-label">Triage Status</label>
                <select
                  className="select"
                  value={activeDetail.status}
                  onChange={(e) => handleStatusChange(activeDetail.id, e.target.value)}
                >
                  <option value="open">Open</option>
                  <option value="investigating">Investigating</option>
                  <option value="resolved">Resolved</option>
                  <option value="false_positive">False Positive</option>
                </select>
              </div>

              <div style={{ marginTop: 14 }}>
                <div className="form-label">Supporting Evidence</div>
                {(activeDetail.evidence || []).length === 0 ? (
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No evidence records linked yet.</p>
                ) : (
                  activeDetail.evidence.map((ev, i) => (
                    <div
                      key={ev.id || i}
                      style={{
                        padding: 10,
                        borderRadius: 8,
                        border: '1px solid var(--border)',
                        marginBottom: 8,
                        fontSize: '0.85rem',
                      }}
                    >
                      <div>{ev.description}</div>
                      <div className="mono" style={{ color: 'var(--text-muted)', marginTop: 4 }}>
                        Source: {ev.source_reference || 'Log event'}
                      </div>
                    </div>
                  ))
                )}
              </div>

              <div style={{ marginTop: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Created: {formatDate(activeDetail.created_at)}
                </span>
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => onInvestigate(activeDetail.id)}
                >
                  Investigate with AI
                </button>
              </div>
            </div>
          ) : (
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
              Select an incident from the list to inspect evidence and triage options.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
