export function StatCard({ label, value, subtitle }) {
  return (
    <div className="card">
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      {subtitle ? (
        <div style={{ marginTop: 6, fontSize: '0.82rem', color: 'var(--text-secondary)' }}>{subtitle}</div>
      ) : null}
    </div>
  );
}
