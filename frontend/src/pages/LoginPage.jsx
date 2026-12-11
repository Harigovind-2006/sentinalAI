import { useState } from 'react';
import { useAuth } from '../hooks/useAuth';

export function LoginPage() {
  const { login, register, enterDemoMode } = useAuth();
  const [mode, setMode] = useState('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (mode === 'login') {
        await login(email, password);
      } else {
        await register(email, password);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="brand" style={{ padding: '0 0 16px', marginBottom: 20 }}>
          <div className="brand-mark">S</div>
          <div>
            <div className="brand-title">SentinelAI</div>
            <div className="brand-sub">Autonomous Cybersecurity Investigation</div>
          </div>
        </div>

        <h2 style={{ marginTop: 0, marginBottom: 6 }}>
          {mode === 'login' ? 'Sign in to SOC Console' : 'Create Analyst Account'}
        </h2>
        <p style={{ marginTop: 0, marginBottom: 18, color: 'var(--text-secondary)', fontSize: '0.88rem' }}>
          Investigate security logs with deterministic detection, RAG threat intel, and LangGraph agents.
        </p>

        {error ? <div className="alert alert-error">{error}</div> : null}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label" htmlFor="email">
              Email Address
            </label>
            <input
              id="email"
              type="email"
              className="input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="analyst@company.com"
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label" htmlFor="password">
              Password
            </label>
            <input
              id="password"
              type="password"
              className="input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Minimum 8 characters"
              minLength={8}
              required
            />
          </div>

          <button type="submit" className="btn btn-primary" style={{ width: '100%' }} disabled={loading}>
            {loading ? 'Authenticating...' : mode === 'login' ? 'Sign In' : 'Register'}
          </button>
        </form>

        <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 16, fontSize: '0.85rem' }}>
          <button
            type="button"
            className="btn btn-sm"
            onClick={() => {
              setMode(mode === 'login' ? 'register' : 'login');
              setError('');
            }}
          >
            {mode === 'login' ? 'Need an account? Register' : 'Already have an account? Sign In'}
          </button>

          <button type="button" className="btn btn-sm" onClick={enterDemoMode}>
            Offline Demo Mode
          </button>
        </div>
      </div>
    </div>
  );
}
