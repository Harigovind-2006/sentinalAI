import { useEffect, useState } from 'react';
import { SeverityBadge } from '../components/common/SeverityBadge';
import { api } from '../services/api';
import { formatConfidence } from '../utils/formatters';

export function ReportsPage({ activeReportId, isDemo }) {
  const [report, setReport] = useState(null);
  const [ragQuery, setRagQuery] = useState('');
  const [ragResults, setRagResults] = useState([]);
  const [kbTitle, setKbTitle] = useState('');
  const [kbSource, setKbSource] = useState('MITRE ATT&CK');
  const [kbContent, setKbContent] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    if (!activeReportId || isDemo) return;

    api
      .getReport(activeReportId)
      .then(setReport)
      .catch((err) => setError(err.message));
  }, [activeReportId, isDemo]);

  const activeReport =
    isDemo && activeReportId
      ? {
          id: activeReportId,
          summary: 'Potential brute-force credential access sequence detected against account admin.',
          report_content: {
            title: 'Repeated Failed Authentication Attempts Followed by Success',
            severity: 'high',
            confidence: 0.85,
            executive_summary:
              'Five failed authentication attempts from 185.220.101.4 were followed by a successful login for admin.',
            supporting_evidence: [
              'RULE-AUTH-002 matched 6 authentication events.',
              'MITRE ATT&CK T1110: Brute Force indicators observed.',
            ],
            recommended_actions: [
              { priority: 'P1', action: 'Rotate admin credentials and revoke active sessions.' },
              { priority: 'P2', action: 'Enforce MFA and rate-limiting on authentication endpoints.' },
            ],
          },
        }
      : report;

  const handleDownloadPdf = async () => {
    if (!report || isDemo) return;
    try {
      const blob = await api.downloadReportPdf(report.id);
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `sentinelai_report_${report.id}.pdf`;
      link.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleRagSearch = async (e) => {
    e.preventDefault();
    if (!ragQuery.trim()) return;
    setError('');
    try {
      if (isDemo) {
        setRagResults([
          {
            chunk_id: 'demo-t1110',
            title: 'MITRE ATT&CK T1110 - Brute Force',
            source: 'MITRE ATT&CK',
            score: 0.91,
            text: 'Adversaries may use brute force techniques to gain access to accounts when passwords are unknown.',
          },
        ]);
      } else {
        const res = await api.queryKnowledge(ragQuery, 5);
        setRagResults(res.results || []);
      }
    } catch (err) {
      setError(err.message);
    }
  };

  const handleIndexDoc = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    try {
      if (isDemo) {
        setMessage('Demo Mode: Document simulated as indexed.');
      } else {
        const res = await api.indexKnowledge({
          title: kbTitle,
          source: kbSource,
          content: kbContent,
        });
        setMessage(`Indexed "${res.title}" (${res.chunk_count} chunks).`);
        setKbTitle('');
        setKbContent('');
      }
    } catch (err) {
      setError(err.message);
    }
  };

  const content = activeReport?.report_content || {};

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Investigation Reports & Threat Intel RAG</h1>
          <p className="page-subtitle">Review generated incident reports, export PDFs, and manage cybersecurity knowledge.</p>
        </div>
        {activeReport && !isDemo ? (
          <button type="button" className="btn btn-primary" onClick={handleDownloadPdf}>
            Download PDF Report
          </button>
        ) : null}
      </div>

      {error ? <div className="alert alert-error">{error}</div> : null}
      {message ? <div className="alert alert-success">{message}</div> : null}

      <div className="card" style={{ marginBottom: 20 }}>
        <h3 className="card-title">Investigation Report</h3>
        {activeReport ? (
          <div>
            <div style={{ display: 'flex', gap: 12, alignItems: 'center', marginBottom: 10 }}>
              <SeverityBadge severity={content.severity} />
              <span className="mono" style={{ fontSize: '0.85rem' }}>
                Confidence: {formatConfidence(content.confidence)}
              </span>
            </div>
            <h4 style={{ margin: '6px 0 10px' }}>{content.title || 'Incident Report'}</h4>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.92rem', marginBottom: 14 }}>
              {content.executive_summary || activeReport.summary}
            </p>
            {(content.recommended_actions || []).length > 0 ? (
              <div>
                <div className="form-label">Recommended Defensive Actions</div>
                <ul style={{ margin: 0, paddingLeft: 18, color: 'var(--text-secondary)', lineHeight: 1.65 }}>
                  {content.recommended_actions.map((act, idx) => (
                    <li key={idx}>
                      <strong>[{act.priority || 'P2'}]</strong> {act.action}
                    </li>
                  ))}
                </ul>
              </div>
            ) : null}
          </div>
        ) : (
          <p style={{ color: 'var(--text-secondary)', margin: 0 }}>
            Complete an AI Investigation to view and export its final report here.
          </p>
        )}
      </div>

      <div className="grid-2">
        <div className="card">
          <h3 className="card-title">Query Cybersecurity Knowledge Base</h3>
          <form onSubmit={handleRagSearch} style={{ display: 'flex', gap: 8, marginBottom: 14 }}>
            <input
              type="text"
              className="input"
              placeholder="e.g. brute force SSH mitigation"
              value={ragQuery}
              onChange={(e) => setRagQuery(e.target.value)}
            />
            <button type="submit" className="btn btn-primary">
              Search
            </button>
          </form>
          {ragResults.map((item) => (
            <div
              key={item.chunk_id}
              style={{ padding: 10, borderRadius: 8, border: '1px solid var(--border)', marginBottom: 8 }}
            >
              <div style={{ fontWeight: 600, fontSize: '0.88rem' }}>
                {item.title} <span className="mono">({item.source} • {Math.round(item.score * 100)}%)</span>
              </div>
              <p style={{ margin: '6px 0 0', fontSize: '0.84rem', color: 'var(--text-secondary)' }}>{item.text}</p>
            </div>
          ))}
        </div>

        <div className="card">
          <h3 className="card-title">Index New Knowledge Document</h3>
          <form onSubmit={handleIndexDoc}>
            <div className="form-group">
              <label className="form-label">Document Title</label>
              <input
                type="text"
                className="input"
                value={kbTitle}
                onChange={(e) => setKbTitle(e.target.value)}
                placeholder="NIST SP 800-61 Containment Guide"
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">Source Framework</label>
              <select className="select" value={kbSource} onChange={(e) => setKbSource(e.target.value)}>
                <option value="MITRE ATT&CK">MITRE ATT&CK</option>
                <option value="OWASP">OWASP</option>
                <option value="NIST SP 800-61">NIST SP 800-61</option>
                <option value="CISA">CISA</option>
                <option value="Internal">Internal Documentation</option>
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Document Content</label>
              <textarea
                className="textarea"
                rows={4}
                value={kbContent}
                onChange={(e) => setKbContent(e.target.value)}
                placeholder="Paste cybersecurity guidance or advisory text..."
                required
              />
            </div>
            <button type="submit" className="btn btn-primary">
              Index into Vector Store
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
