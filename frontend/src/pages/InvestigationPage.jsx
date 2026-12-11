import { useState } from 'react';
import { SeverityBadge } from '../components/common/SeverityBadge';
import { useInvestigationPolling } from '../hooks/useInvestigationPolling';
import { api } from '../services/api';
import { formatConfidence, formatDate } from '../utils/formatters';

export function InvestigationPage({
  activeProjectId,
  incidents,
  selectedIncidentId,
  activeInvestigationId,
  isDemo,
  onInvestigationStarted,
  onViewReport,
}) {
  const [chosenIncidentId, setChosenIncidentId] = useState(selectedIncidentId || incidents[0]?.id || '');
  const [starting, setStarting] = useState(false);
  const [startError, setStartError] = useState('');
  const [demoInvestigation, setDemoInvestigation] = useState(null);

  const { investigation: polledInvestigation, error: pollError } = useInvestigationPolling(
    activeInvestigationId,
    isDemo
  );

  const investigation = isDemo ? demoInvestigation : polledInvestigation;

  const handleStart = async () => {
    const targetId = chosenIncidentId || selectedIncidentId || incidents[0]?.id;
    if (!targetId) {
      setStartError('Select an incident to investigate.');
      return;
    }
    setStartError('');
    setStarting(true);
    try {
      if (isDemo) {
        const mockInv = {
          id: `demo-inv-${Date.now()}`,
          incident_id: targetId,
          status: 'completed',
          started_at: new Date().toISOString(),
          completed_at: new Date().toISOString(),
          report_id: 'demo-report-1',
          agent_executions: [
            { agent_name: 'Log Analysis Agent', status: 'completed', output: { suspicious_event_count: 6 } },
            { agent_name: 'Threat Intelligence Agent', status: 'completed', output: { retrieved_count: 2 } },
            {
              agent_name: 'Investigation Agent',
              status: 'completed',
              output: {
                summary: 'Potential brute-force credential access sequence detected against account admin.',
                uncertainties: ['Endpoint telemetry was not included in the uploaded log.'],
              },
            },
            { agent_name: 'Risk Assessment Agent', status: 'completed', output: { severity: 'high', confidence: 0.85 } },
            {
              agent_name: 'Response Agent',
              status: 'completed',
              output: {
                recommendations: [
                  { priority: 'P1', action: 'Rotate admin credentials and verify active sessions.' },
                  { priority: 'P2', action: 'Rate-limit or block 185.220.101.4 at perimeter firewall.' },
                ],
              },
            },
            { agent_name: 'Report Generator Agent', status: 'completed', output: { title: 'Incident Report' } },
          ],
        };
        setDemoInvestigation(mockInv);
        onInvestigationStarted(mockInv.id);
      } else {
        const res = await api.startInvestigation(activeProjectId, targetId);
        onInvestigationStarted(res.id);
      }
    } catch (err) {
      setStartError(err.message);
    } finally {
      setStarting(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">AI Multi-Agent Investigation</h1>
          <p className="page-subtitle">
            Coordinate LangGraph agents with RAG threat intelligence to investigate potential incidents.
          </p>
        </div>
      </div>

      {startError || pollError ? <div className="alert alert-error">{startError || pollError}</div> : null}

      <div className="card" style={{ marginBottom: 20 }}>
        <h3 className="card-title">Launch Investigation</h3>
        <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'center' }}>
          <select
            className="select"
            style={{ maxWidth: 420 }}
            value={chosenIncidentId || selectedIncidentId || ''}
            onChange={(e) => setChosenIncidentId(e.target.value)}
          >
            <option value="">-- Select an incident --</option>
            {incidents.map((inc) => (
              <option key={inc.id} value={inc.id}>
                [{inc.severity.toUpperCase()}] {inc.title}
              </option>
            ))}
          </select>
          <button type="button" className="btn btn-primary" onClick={handleStart} disabled={starting}>
            {starting ? 'Starting Agents...' : 'Run LangGraph Investigation'}
          </button>
        </div>
      </div>

      {investigation ? (
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <div>
              <h3 className="card-title" style={{ marginBottom: 4 }}>
                Investigation <span className="mono">{investigation.id}</span>
              </h3>
              <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                Started: {formatDate(investigation.started_at)}
              </span>
            </div>
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              <SeverityBadge severity={investigation.status === 'completed' ? 'low' : 'medium'} />
              <span className="mono">{investigation.status}</span>
              {investigation.report_id ? (
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => onViewReport(investigation.report_id)}
                >
                  Open Final Report
                </button>
              ) : null}
            </div>
          </div>

          {(investigation.agent_executions || []).map((step, idx) => (
            <div key={step.id || idx} className="agent-step">
              <div>
                <div style={{ fontWeight: 600 }}>{step.agent_name}</div>
                <div style={{ fontSize: '0.83rem', color: 'var(--text-secondary)', marginTop: 4 }}>
                  {step.output?.summary ||
                    (step.output?.severity
                      ? `Severity: ${step.output.severity} (Confidence: ${formatConfidence(step.output.confidence)})`
                      : JSON.stringify(step.output).slice(0, 140))}
                </div>
              </div>
              <span className="badge badge-low">{step.status}</span>
            </div>
          ))}
        </div>
      ) : (
        <div className="card">
          <p style={{ color: 'var(--text-secondary)', margin: 0 }}>
            Select an incident above and click <strong>Run LangGraph Investigation</strong> to view live agent progress.
          </p>
        </div>
      )}
    </div>
  );
}
