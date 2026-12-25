import React, { useState, useEffect } from 'react';
import { Radio, AlertTriangle, ShieldCheck, Zap, Activity } from 'lucide-react';

const TELEMETRY_EVENTS = [
  { level: 'CRITICAL', loc: 'HAMIRPUR, UP', text: 'Work #WRK-91485 flagged: Sanction bottleneck (531 days) + 100% funds disbursed with stalled physical stage', code: 'EVD-91485' },
  { level: 'HIGH', loc: 'BUDAUN, UP', text: 'Potential Duplicate Scope: Work #WRK-89240 exhibits 94.2% LSA semantic cosine similarity to adjacent streetlight project', code: 'EVD-89240' },
  { level: 'ALERT', loc: 'PATNA, BIHAR', text: 'Fiscal Year-End Surge: 18 works sanctioned in 48-hr window during March Rush without prior technical clearance', code: 'EVD-74102' },
  { level: 'MONITOR', loc: 'SIDDHARTHNAGAR, UP', text: 'Batch Procurement: 108 library equipment packages identified as legitimate multi-village distribution', code: 'EVD-62118' },
  { level: 'CRITICAL', loc: 'VARANASI, UP', text: 'Contractor Dominance: Single vendor awarded 82.4% of municipal infrastructure projects across 3 blocks', code: 'EVD-51204' },
  { level: 'SYSTEM', loc: 'NATIONAL REPO', text: 'Ensemble Anomaly Engine synchronized: 25,041 works active | 16,849 explainable alerts | Cold-start latency 1.66ms', code: 'SYS-SYNC' },
];

export default function SurveillanceTicker() {
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentIndex((prev) => (prev + 1) % TELEMETRY_EVENTS.length);
    }, 4500);
    return () => clearInterval(timer);
  }, []);

  const event = TELEMETRY_EVENTS[currentIndex];

  const getBadgeStyle = (level) => {
    switch (level) {
      case 'CRITICAL':
        return { bg: 'rgba(239, 68, 68, 0.2)', border: '#ef4444', text: '#fca5a5' };
      case 'HIGH':
        return { bg: 'rgba(249, 115, 22, 0.2)', border: '#f97316', text: '#fdba74' };
      case 'ALERT':
        return { bg: 'rgba(234, 179, 8, 0.2)', border: '#eab308', text: '#fde047' };
      case 'SYSTEM':
        return { bg: 'rgba(59, 130, 246, 0.2)', border: '#3b82f6', text: '#93c5fd' };
      default:
        return { bg: 'rgba(16, 185, 129, 0.2)', border: '#10b981', text: '#6ee7b7' };
    }
  };

  const badge = getBadgeStyle(event.level);

  return (
    <div className="surveillance-ticker-container">
      <div className="ticker-label">
        <span className="ticker-pulse-dot" />
        <Activity size={13} className="ticker-pulse-icon" />
        <span>LIVE TELEMETRY</span>
      </div>

      <div className="ticker-content" key={currentIndex}>
        <span
          className="ticker-badge"
          style={{
            backgroundColor: badge.bg,
            borderColor: badge.border,
            color: badge.text,
          }}
        >
          {event.level}
        </span>

        <span className="ticker-loc">[{event.loc}]</span>

        <span className="ticker-text">{event.text}</span>

        <span className="ticker-code font-mono">{event.code}</span>
      </div>

      <div className="ticker-meta">
        <span className="ticker-stat">STATUS: <strong>NOMINAL</strong></span>
        <span className="ticker-stat">LATENCY: <strong>1.66ms</strong></span>
      </div>
    </div>
  );
}
