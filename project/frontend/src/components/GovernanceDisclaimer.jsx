import React from 'react';
import { ShieldAlert } from 'lucide-react';

export default function GovernanceDisclaimer({ compact = false }) {
  if (compact) {
    return (
      <div className="governance-disclaimer" style={{ padding: '8px 12px', marginTop: '12px' }}>
        <ShieldAlert size={16} className="governance-icon" />
        <div>
          <span className="governance-title" style={{ fontSize: '0.75rem' }}>Statutory Decision-Support Notice: </span>
          <span className="governance-text" style={{ fontSize: '0.75rem' }}>
            Alerts and risk scores are screening indicators for human verification, not findings of fraud, corruption, or financial misconduct.
          </span>
        </div>
      </div>
    );
  }

  return (
    <div className="governance-disclaimer" role="note" aria-label="Statutory Governance Notice">
      <ShieldAlert size={22} className="governance-icon" />
      <div>
        <h4 className="governance-title">Statutory Governance &amp; Administrative Decision-Support Notice</h4>
        <p className="governance-text">
          This information is decision-support output. Alerts are not findings of fraud, corruption, misconduct, or financial wrongdoing.
          AI-generated alerts must be validated using official records, documentary evidence, physical inspection where appropriate, and due administrative process.
        </p>
      </div>
    </div>
  );
}
