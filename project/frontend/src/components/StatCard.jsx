import React from 'react';

export default function StatCard({ label, value, subtext, icon: Icon, tone = 'default' }) {
  let iconBg = 'var(--bg-muted)';
  let iconColor = 'var(--primary-700)';

  if (tone === 'critical') {
    iconBg = 'var(--critical-bg)';
    iconColor = 'var(--critical-solid)';
  } else if (tone === 'high') {
    iconBg = 'var(--high-bg)';
    iconColor = 'var(--high-solid)';
  } else if (tone === 'medium') {
    iconBg = 'var(--medium-bg)';
    iconColor = 'var(--medium-solid)';
  } else if (tone === 'low') {
    iconBg = 'var(--low-bg)';
    iconColor = 'var(--low-solid)';
  }

  return (
    <div className="stat-card">
      <div>
        <div className="stat-label">{label}</div>
        <div className="stat-value">{value}</div>
        {subtext && <div className="stat-subtext">{subtext}</div>}
      </div>
      {Icon && (
        <div className="stat-icon" style={{ backgroundColor: iconBg, color: iconColor }}>
          <Icon size={22} aria-hidden="true" />
        </div>
      )}
    </div>
  );
}
