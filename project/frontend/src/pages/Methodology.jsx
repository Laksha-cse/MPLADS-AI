import React from 'react';
import { BookOpen, Shield, Cpu, Scale, FileText, CheckCircle2 } from 'lucide-react';

export default function Methodology() {
  const signalFamilies = [
    {
      title: 'Phase 3B: Lifecycle & Stagnation Analytics',
      desc: 'Evaluates duration anomalies across recommendation, sanction, and completion milestones. Detects prolonged post-sanction stagnation without recorded implementation progress.'
    },
    {
      title: 'Phase 3C: Expenditure & Cost Analytics',
      desc: 'Analyzes financial disbursement velocities, cost-to-sanction variances, round-number payment clustering, and Benford first-digit distribution patterns.'
    },
    {
      title: 'Phase 3D: Similar Work & Duplicate Screening',
      desc: 'Applies TF-IDF vectorization, cosine similarity, and Levenshtein distance across normalized project scopes within the same district to flag potential duplicate proposals for verification.'
    },
    {
      title: 'Phase 3E: General Anomaly Detection',
      desc: 'Identifies operational deviations, statistical outliers across peer implementing authorities, and missing clerical completion dates requiring administrative reconciliation.'
    },
    {
      title: 'Phase 3F: Composite Risk Scoring',
      desc: 'Synthesizes observable empirical evidence families into a normalized composite risk score (0–100) using transparent linear weights, cross-signal compound escalation, and evidence coverage gating.'
    },
    {
      title: 'Phase 3G: Explainable Alert Generation',
      desc: 'Translates high-risk indicators into 17 standardized alert archetypes, furnishing each alert with plain-language summaries, itemized evidence baselines, and sequenced action directives for District Magistrates.'
    }
  ];

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <BookOpen size={26} color="var(--primary-700)" />
          Audit Methodology &amp; Analytical Framework
        </h1>
        <p className="page-description">
          Transparency and explainability architecture for the MPLADS AI Decision-Support Pipeline.
        </p>
      </div>

      {/* Overview Card */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: 'var(--primary-900)', marginBottom: '10px' }}>
          System Objective &amp; Governance Boundaries
        </h3>
        <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
          The MPLADS AI Monitoring and Risk Intelligence portal provides an <strong>automated, objective triage mechanism</strong> for administrative authorities overseeing the Members of Parliament Local Area Development Scheme. It does <em>not</em> render legal findings, confirm fraud, or accuse individuals. Rather, it filters through 25,041 development works to identify which specific projects present statistical anomalies warranting manual review.
        </p>
      </div>

      {/* Signal Families Grid */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <h3 style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--primary-900)', marginBottom: '16px' }}>
          Integrated Analytical Signal Families
        </h3>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '16px' }}>
          {signalFamilies.map((fam, idx) => (
            <div
              key={idx}
              style={{
                padding: '16px',
                border: '1px solid var(--border-color)',
                borderRadius: 'var(--radius-md)',
                backgroundColor: 'var(--bg-muted)'
              }}
            >
              <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: 'var(--primary-900)', marginBottom: '6px' }}>
                {fam.title}
              </h4>
              <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', lineHeight: 1.5 }}>
                {fam.desc}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Transparency Note */}
      <div className="card">
        <h3 style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--primary-900)', marginBottom: '12px' }}>
          Operational Transparency &amp; Capabilities Disclosure
        </h3>
        <ul style={{ paddingLeft: '20px', fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
          <li><strong>Data Inputs:</strong> Derived strictly from official public MPLADS portal records published by the Ministry of Statistics and Programme Implementation (MoSPI).</li>
          <li><strong>Evidence Coverage:</strong> Works with data gaps or missing milestones are explicitly flagged with low evidence coverage rather than receiving inflated risk scores.</li>
          <li><strong>Due Process Requirement:</strong> Field inspection, physical engineering verification, and documentary audit must be performed by competent district nodal authorities before administrative action is taken.</li>
        </ul>
      </div>
    </div>
  );
}
