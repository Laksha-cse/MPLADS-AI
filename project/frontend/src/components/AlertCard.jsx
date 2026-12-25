import React from 'react';
import SeverityBadge from './SeverityBadge';
import RiskBadge from './RiskBadge';
import { ExternalLink, ArrowRight, MapPin, User } from 'lucide-react';

export default function AlertCard({ alert, onSelectAlert, onSelectWork }) {
  if (!alert) return null;

  return (
    <div
      className="card"
      style={{
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        cursor: onSelectAlert ? 'pointer' : 'default',
        padding: '16px 18px',
      }}
      onClick={() => onSelectAlert && onSelectAlert(alert.alert_id)}
    >
      <div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span className="font-mono" style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--primary-700)' }}>
              {alert.alert_id}
            </span>
            <SeverityBadge severity={alert.alert_severity} />
          </div>
          {alert.risk_tier && <RiskBadge tier={alert.risk_tier} />}
        </div>

        <h4 style={{ fontSize: '0.92rem', fontWeight: 600, color: 'var(--primary-900)', marginBottom: '6px' }}>
          {alert.alert_type?.replace(/_/g, ' ')}
        </h4>

        {alert.alert_summary && (
          <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginBottom: '10px', lineHeight: 1.45 }}>
            {alert.alert_summary}
          </p>
        )}
      </div>

      <div style={{ 
        paddingTop: '10px', 
        borderTop: '1px solid var(--border-color)',
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'space-between',
        fontSize: '0.78rem',
        color: 'var(--text-light)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <MapPin size={13} />
          <span>{alert.district}, {alert.state}</span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          {alert.work_id && onSelectWork && (
            <button
              className="btn btn-secondary btn-sm"
              style={{ fontSize: '0.72rem', padding: '3px 7px' }}
              onClick={(e) => {
                e.stopPropagation();
                onSelectWork(alert.work_id);
              }}
              title="Inspect parent work record"
            >
              Work Dossier
              <ArrowRight size={12} />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
