import React from 'react';
import { ClipboardList, Shield, ArrowRight, UserCheck } from 'lucide-react';

export default function ActionPanel({ actions = [] }) {
  if (!actions || actions.length === 0) {
    return (
      <div style={{ padding: '16px', color: 'var(--text-light)', fontStyle: 'italic', background: 'var(--bg-muted)', borderRadius: 'var(--radius-md)' }}>
        No administrative action directives generated for this item.
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
      {actions.map((act, idx) => {
        const isImmediate = act.action_priority === 'IMMEDIATE' || act.action_priority === 'HIGH';

        return (
          <div
            key={act.action_id || idx}
            style={{
              padding: '16px',
              border: '1px solid var(--border-color)',
              borderRadius: 'var(--radius-md)',
              backgroundColor: '#ffffff',
              boxShadow: 'var(--shadow-sm)',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span
                  style={{
                    width: '26px',
                    height: '26px',
                    borderRadius: '50%',
                    backgroundColor: isImmediate ? 'var(--critical-bg)' : 'var(--primary-50)',
                    color: isImmediate ? 'var(--critical-solid)' : 'var(--primary-700)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 700,
                    fontSize: '0.8rem',
                  }}
                >
                  {idx + 1}
                </span>
                <strong style={{ fontSize: '0.9rem', color: 'var(--primary-900)' }}>
                  {act.action_code?.replace(/_/g, ' ') || 'Action Directive'}
                </strong>
              </div>

              <span className={`badge ${isImmediate ? 'badge-critical' : 'badge-neutral'}`}>
                {act.action_priority || 'ROUTINE'}
              </span>
            </div>

            <p style={{ fontSize: '0.85rem', color: 'var(--text-main)', marginTop: '6px', lineHeight: 1.5 }}>
              {act.action_description}
            </p>

            <div style={{ 
              marginTop: '12px', 
              paddingTop: '10px', 
              borderTop: '1px dashed var(--border-color)',
              display: 'flex',
              flexWrap: 'wrap',
              gap: '16px',
              fontSize: '0.78rem',
              color: 'var(--text-muted)'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                <UserCheck size={14} color="var(--primary-600)" />
                <span><strong>Target Authority:</strong> {act.target_authority || 'District Authority / Nodal Agency'}</span>
              </div>
              {act.evidence_basis && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Shield size={14} color="var(--text-light)" />
                  <span><strong>Basis:</strong> {act.evidence_basis}</span>
                </div>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
