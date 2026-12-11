const DEFAULT_API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export function getApiBaseUrl() {
  return localStorage.getItem('sentinelai_api_url') || DEFAULT_API_URL;
}

export function setApiBaseUrl(url) {
  localStorage.setItem('sentinelai_api_url', url.replace(/\/+$/, ''));
}

async function request(path, options = {}) {
  const token = localStorage.getItem('sentinelai_token');
  const headers = new Headers(options.headers || {});
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const response = await fetch(`${getApiBaseUrl()}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const errData = await response.json();
      message = errData.detail || message;
    } catch {
      // ignore non-JSON errors
    }
    throw new Error(message);
  }

  if (options.rawResponse) {
    return response;
  }
  return response.json();
}

export const api = {
  checkHealth: () => request('/health'),

  register: (email, password) =>
    request('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),

  login: (email, password) =>
    request('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),

  listProjects: () => request('/api/projects'),

  createProject: (name, description = '') =>
    request('/api/projects', {
      method: 'POST',
      body: JSON.stringify({ name, description }),
    }),

  uploadLog: (projectId, file) => {
    const formData = new FormData();
    formData.append('project_id', projectId);
    formData.append('file', file);
    return request('/api/logs/upload', {
      method: 'POST',
      body: formData,
    });
  },

  getParsedLog: (fileId) => request(`/api/logs/${fileId}`),

  listIncidents: (projectId, statusFilter = '') => {
    const params = new URLSearchParams({ project_id: projectId });
    if (statusFilter) params.set('status', statusFilter);
    return request(`/api/incidents?${params.toString()}`);
  },

  getIncident: (incidentId) => request(`/api/incidents/${incidentId}`),

  updateIncident: (incidentId, payload) =>
    request(`/api/incidents/${incidentId}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),

  startInvestigation: (projectId, incidentId) =>
    request('/api/investigations', {
      method: 'POST',
      body: JSON.stringify({ project_id: projectId, incident_id: incidentId }),
    }),

  getInvestigation: (investigationId) => request(`/api/investigations/${investigationId}`),

  indexKnowledge: (payload) =>
    request('/api/knowledge/index', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  queryKnowledge: (query, topK = 5, sourceFilter = null) =>
    request('/api/knowledge/query', {
      method: 'POST',
      body: JSON.stringify({ query, top_k: topK, source_filter: sourceFilter }),
    }),

  getReport: (reportId) => request(`/api/reports/${reportId}`),

  downloadReportPdf: async (reportId) => {
    const res = await request(`/api/reports/${reportId}/pdf`, { rawResponse: true });
    return res.blob();
  },
};
