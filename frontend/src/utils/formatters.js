export function formatDate(isoString) {
  if (!isoString) return '—';
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return String(isoString);
  return date.toLocaleString();
}

export function formatConfidence(value) {
  if (typeof value !== 'number') return '—';
  return `${Math.round(value * 100)}%`;
}

export function severityClass(severity) {
  switch ((severity || '').toLowerCase()) {
    case 'critical':
      return 'badge badge-critical';
    case 'high':
      return 'badge badge-high';
    case 'medium':
      return 'badge badge-medium';
    case 'low':
      return 'badge badge-low';
    default:
      return 'badge badge-info';
  }
}
