import React from 'react';
import { AlertCircle, AlertTriangle, Info, CheckCircle2, HelpCircle } from 'lucide-react';

export default function RiskBadge({ tier, showIcon = true }) {
  if (!tier) return <span className="badge badge-neutral">—</span>;

  const normalized = String(tier).toUpperCase().trim();

  let badgeClass = 'badge-neutral';
  let label = tier;
  let Icon = Info;

  if (normalized.includes('CRITICAL')) {
    badgeClass = 'badge-critical';
    label = 'Critical Review';
    Icon = AlertCircle;
  } else if (normalized.includes('HIGH')) {
    badgeClass = 'badge-high';
    label = 'High Review';
    Icon = AlertTriangle;
  } else if (normalized.includes('MEDIUM')) {
    badgeClass = 'badge-medium';
    label = 'Medium Review';
    Icon = AlertTriangle;
  } else if (normalized.includes('LOW')) {
    badgeClass = 'badge-low';
    label = 'Low Review';
    Icon = CheckCircle2;
  } else if (normalized.includes('STANDARD')) {
    badgeClass = 'badge-low';
    label = 'Standard';
    Icon = CheckCircle2;
  } else if (normalized.includes('INSUFFICIENT')) {
    badgeClass = 'badge-neutral';
    label = 'Insufficient Evidence';
    Icon = HelpCircle;
  }

  return (
    <span className={`badge ${badgeClass}`} title={`Administrative Tier: ${label}`}>
      {showIcon && <Icon size={12} aria-hidden="true" />}
      <span>{label}</span>
    </span>
  );
}
