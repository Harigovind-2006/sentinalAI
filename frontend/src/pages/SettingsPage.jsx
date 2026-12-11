import { useState } from 'react';
import { api, getApiBaseUrl, setApiBaseUrl } from '../services/api';

export function SettingsPage({ isDemo, onCreateProject }) {
  const [projectName, setProjectName] = useState('');
  const [projectDesc, setProjectDesc] = useState('');
  const [apiUrl, setApiUrl] = useState(getApiBaseUrl());
  const [healthStatus, setHealthStatus] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const handleCreateProject = async (e) => {
    e.preventDefault();
    if (!projectName.trim()) return;
    setError('');
    setMessage('');
    try {
      await onCreateProject(projectName.trim(), projectDesc.trim());
      setProjectName('');
      setProjectDesc('');
      setMessage('Project created successfully.');
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSaveApi = async (e) => {
    e.preventDefault();
    setError('');
    setHealthStatus('');
    setApiBaseUrl(apiUrl);
    if (isDemo) {
      setHealthStatus('Saved API URL (Demo Mode active).');
      return;
    }
    try {
      const res = await api.checkHealth();
      setHealthStatus(`Connected: ${res.app} (${res.env})`);
    } catch (err) {
      setError(`Health check failed: ${err.message}`);
    }
  };

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Settings & Project Configuration</h1>
          <p className="page-subtitle">Create investigation workspaces and verify backend API connectivity.</p>
        </div>
      </div>

      {error ? <div className="alert alert-error">{error}</div> : null}
      {message ? <div className="alert alert-success">{message}</div> : null}
      {healthStatus ? <div className="alert alert-success">{healthStatus}</div> : null}

      <div className="grid-2">
        <div className="card">
          <h3 className="card-title">Create New Project</h3>
          <form onSubmit={handleCreateProject}>
            <div className="form-group">
              <label className="form-label">Project Name</label>
              <input
                type="text"
                className="input"
                value={projectName}
                onChange={(e) => setProjectName(e.target.value)}
                placeholder="Production SSH Audit"
                required
              />
            </div>
            <div className="form-group">
              <label className="form-label">Description</label>
              <textarea
                className="textarea"
                rows={3}
                value={projectDesc}
                onChange={(e) => setProjectDesc(e.target.value)}
                placeholder="Optional scope or environment notes"
              />
            </div>
            <button type="submit" className="btn btn-primary">
              Create Project
            </button>
          </form>
        </div>

        <div className="card">
          <h3 className="card-title">Backend API Connection</h3>
          <form onSubmit={handleSaveApi}>
            <div className="form-group">
              <label className="form-label">FastAPI Base URL</label>
              <input
                type="url"
                className="input"
                value={apiUrl}
                onChange={(e) => setApiUrl(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="btn btn-primary">
              Save & Test Connection
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
