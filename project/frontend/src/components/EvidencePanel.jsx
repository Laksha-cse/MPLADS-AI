import React from 'react';
import { FileText, AlertTriangle, CheckCircle } from 'lucide-react';

export default function EvidencePanel({ evidence = [] }) {
  if (!evidence || evidence.length === 0) {
    return (
      <div style={{ padding: '16px', color: 'var(--text-light)', fontStyle: 'italic', background: 'var(--bg-muted)', borderRadius: 'var(--radius-md)' }}>
        No empirical evidence records registered for this item.
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      {evidence.map((item, idx) => {
        const isHighStrength = item.is_high_strength_signal === 1;

        return (
          <div
            key={item.evidence_id || idx}
            style={{
              padding: '14px 16px',
              border: '1px solid var(--border-color)',
              borderRadius: 'var(--radius-md)',
              backgroundColor: isHighStrength ? '#fffdf7' : '#ffffff',
              borderLeft: isHighStrength ? '4px solid var(--high-solid)' : '4px solid var(--border-focus)',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <FileText size={16} color="var(--primary-600)" />
                <strong style={{ fontSize: '0.88rem', color: 'var(--primary-900)' }}>
                  {item.signal_name?.replace(/_/g, ' ') || 'Observed Indicator'}
                </strong>
                <span className="badge badge-neutral" style={{ fontSize: '0.7rem' }}>
                  {item.evidence_family || 'EMPIRICAL'}
                </span>
              </div>
              {isHighStrength && (
                <span className="badge badge-high" style={{ fontSize: '0.7rem' }}>
                  <AlertTriangle size={11} /> High Strength Signal
                </span>
              )}
            </div>

            <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', marginBottom: '10px' }}>
              {item.evidence_context || 'Empirical condition captured by analytical pipeline.'}
            </p>

            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
              gap: '8px',
              backgroundColor: 'var(--bg-muted)',
              padding: '10px 12px',
              borderRadius: 'var(--radius-sm)',
              fontSize: '0.78rem'
            }}>
              <div>
                <span style={{ color: 'var(--text-light)', display: 'block' }}>Observed Metric</span>
                <span className="font-mono" style={{ fontWeight: 600, color: 'var(--text-main)' }}>
                  {item.observed_value ?? 'N/A'}
                </span>
              </div>
              <div>
                <span style={{ color: 'var(--text-light)', display: 'block' }}>Benchmark Reference</span>
                <span className="font-mono" style={{ fontWeight: 600, color: 'var(--text-main)' }}>
                  {item.threshold_benchmark ?? 'N/A'}
                </span>
              </div>
              <div>
                <span style={{ color: 'var(--text-light)', display: 'block' }}>Normalized Score</span>
                <span className="font-mono" style={{ fontWeight: 600, color: 'var(--text-main)' }}>
                  {item.family_normalized_score !== undefined ? `${Number(item.family_normalized_score).toFixed(1)} / 100` : 'N/A'}
                </span>
              </div>
              <div>
                <span style={{ color: 'var(--text-light)', display: 'block' }}>Analytical Phase</span>
                <span style={{ fontWeight: 500, color: 'var(--text-muted)' }}>
                  {item.source_phase || 'Phase 3 Analytical Engine'}
                </span>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
