import React from 'react';
import { AlertCircle, AlertTriangle, Info, Bell } from 'lucide-react';

export default function SeverityBadge({ severity, showIcon = true }) {
  if (!severity) return <span className="badge badge-neutral">—</span>;

  const normalized = String(severity).toUpperCase().trim();

  let badgeClass = 'badge-neutral';
  let label = severity;
  let Icon = Info;

  if (normalized.includes('CRITICAL')) {
    badgeClass = 'badge-critical';
    label = 'Critical Alert';
    Icon = AlertCircle;
  } else if (normalized.includes('HIGH')) {
    badgeClass = 'badge-high';
    label = 'High Alert';
    Icon = AlertTriangle;
  } else if (normalized.includes('MEDIUM')) {
    badgeClass = 'badge-medium';
    label = 'Medium Alert';
    Icon = AlertTriangle;
  } else if (normalized.includes('LOW')) {
    badgeClass = 'badge-low';
    label = 'Low Alert';
    Icon = Bell;
  } else if (normalized.includes('INFORMATIONAL')) {
    badgeClass = 'badge-info';
    label = 'Informational';
    Icon = Info;
  }

  return (
    <span className={`badge ${badgeClass}`} title={`Alert Severity: ${label}`}>
      {showIcon && <Icon size={12} aria-hidden="true" />}
      <span>{label}</span>
    </span>
  );
}
