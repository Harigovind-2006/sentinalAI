import { severityClass } from '../../utils/formatters';

export function SeverityBadge({ severity }) {
  return <span className={severityClass(severity)}>{severity || 'info'}</span>;
}
