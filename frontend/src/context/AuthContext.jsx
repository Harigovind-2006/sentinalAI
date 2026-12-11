import { useState } from 'react';
import { api } from '../services/api';
import { AuthContext } from './authContextValue';

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('sentinelai_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState(() => localStorage.getItem('sentinelai_token') || '');

  const saveSession = (authData) => {
    const nextUser = { id: authData.user_id, email: authData.email, demo: Boolean(authData.demo) };
    setUser(nextUser);
    setToken(authData.access_token || '');
    localStorage.setItem('sentinelai_user', JSON.stringify(nextUser));
    if (authData.access_token) {
      localStorage.setItem('sentinelai_token', authData.access_token);
    } else {
      localStorage.removeItem('sentinelai_token');
    }
  };

  const login = async (email, password) => {
    const data = await api.login(email, password);
    saveSession(data);
    return data;
  };

  const register = async (email, password) => {
    const data = await api.register(email, password);
    saveSession(data);
    return data;
  };

  const enterDemoMode = () => {
    saveSession({
      user_id: 'demo-analyst',
      email: 'analyst@sentinelai.local',
      access_token: '',
      demo: true,
    });
  };

  const logout = () => {
    setUser(null);
    setToken('');
    localStorage.removeItem('sentinelai_user');
    localStorage.removeItem('sentinelai_token');
  };

  return (
    <AuthContext.Provider value={{ user, token, isDemo: Boolean(user?.demo), login, register, enterDemoMode, logout }}>
      {children}
    </AuthContext.Provider>
  );
}
