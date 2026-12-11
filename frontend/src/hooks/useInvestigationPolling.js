import { useEffect, useState } from 'react';
import { api } from '../services/api';

export function useInvestigationPolling(investigationId, isDemo = false) {
  const [investigation, setInvestigation] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!investigationId || isDemo) return undefined;

    let active = true;
    let timerId = null;

    const poll = async () => {
      try {
        const data = await api.getInvestigation(investigationId);
        if (!active) return;
        setInvestigation(data);
        if (data.status === 'queued' || data.status === 'running') {
          timerId = setTimeout(poll, 2000);
        }
      } catch (err) {
        if (active) setError(err.message);
      }
    };

    poll();

    return () => {
      active = false;
      if (timerId) clearTimeout(timerId);
    };
  }, [investigationId, isDemo]);

  return { investigation, setInvestigation, error };
}
