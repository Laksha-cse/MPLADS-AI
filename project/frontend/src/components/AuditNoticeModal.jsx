import React from 'react';
import { Printer, X, ShieldAlert, CheckSquare, Download, FileText } from 'lucide-react';
import { formatWorkId, formatCurrency, formatDays } from '../utils/formatters';

export default function AuditNoticeModal({ isOpen, onClose, workData }) {
  if (!isOpen || !workData) return null;

  const basic = workData.basic_info || {};
  const financial = workData.financial_info || {};
  const lifecycle = workData.lifecycle_info || {};
  const risk = workData.risk_info || {};
  const evidenceList = workData.evidence || [];
  const actionsList = workData.recommended_actions || [];

  const idInfo = formatWorkId(basic.work_id);
  const noticeRef = `MOSPI/MPLADS/AUDIT/2026/${idInfo.serial || '00000'}`;

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="audit-modal-overlay" onClick={onClose}>
      <div className="audit-modal-container" onClick={(e) => e.stopPropagation()}>
        
        {/* Top Control Bar (Hidden during printing) */}
        <div className="audit-modal-controls no-print">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <FileText size={18} color="var(--primary)" />
            <span style={{ fontWeight: 600, fontSize: '0.9rem' }}>
              Official Audit Inspection Memorandum (Print &amp; PDF View)
            </span>
          </div>

          <div style={{ display: 'flex', gap: '8px' }}>
            <button
              type="button"
              className="btn btn-primary btn-sm"
              onClick={handlePrint}
              style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
            >
              <Printer size={14} /> Print / Save PDF
            </button>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={onClose}
              aria-label="Close"
            >
              <X size={14} />
            </button>
          </div>
        </div>

        {/* Printable Official Memorandum Document Body */}
        <div className="audit-document-sheet" id="printable-audit-notice">
          
          {/* Government of India Formal Header */}
          <div className="audit-gov-header">
            <div className="gov-emblem-text">
              GOVERNMENT OF INDIA
            </div>
            <div className="gov-ministry-text">
              MINISTRY OF STATISTICS AND PROGRAMME IMPLEMENTATION (MoSPI)
            </div>
            <div className="gov-scheme-text">
              MEMBER OF PARLIAMENT LOCAL AREA DEVELOPMENT SCHEME (MPLADS)
            </div>
            <div className="gov-doc-title">
              FIELD AUDIT &amp; PHYSICAL VERIFICATION MEMORANDUM
            </div>
            <div className="gov-ref-row">
              <span><strong>Notice Reference:</strong> {noticeRef}</span>
              <span><strong>Date of Generation:</strong> 27-Aug-2026</span>
            </div>
          </div>

          <hr className="doc-divider" />

          {/* Project Identification */}
          <div className="doc-section">
            <h4 className="doc-section-title">1. PROJECT IDENTIFICATION &amp; ADMINISTRATIVE METADATA</h4>
            <table className="doc-table">
              <tbody>
                <tr>
                  <td className="doc-label">Project Identifier:</td>
                  <td className="doc-val"><strong>{idInfo.displayCode}</strong></td>
                  <td className="doc-label">Official MoSPI Ref:</td>
                  <td className="doc-val font-mono">{basic.work_id}</td>
                </tr>
                <tr>
                  <td className="doc-label">Project Title:</td>
                  <td className="doc-val" colSpan={3}><strong>{basic.work_title || 'N/A'}</strong></td>
                </tr>
                <tr>
                  <td className="doc-label">Description / Scope:</td>
                  <td className="doc-val" colSpan={3}>{basic.work_description || 'N/A'}</td>
                </tr>
                <tr>
                  <td className="doc-label">Recommending MP:</td>
                  <td className="doc-val">{basic.mp_name || 'N/A'} ({basic.chamber || 'N/A'})</td>
                  <td className="doc-label">Constituency / State:</td>
                  <td className="doc-val">{basic.constituency ? `${basic.constituency}, ` : ''}{basic.state || 'N/A'}</td>
                </tr>
                <tr>
                  <td className="doc-label">Implementing Authority:</td>
                  <td className="doc-val">{basic.authority_designation || basic.raw_ida || 'N/A'}</td>
                  <td className="doc-label">Work Category:</td>
                  <td className="doc-val">{basic.work_category || 'N/A'}</td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Financial Profile */}
          <div className="doc-section">
            <h4 className="doc-section-title">2. FINANCIAL ALLOCATION &amp; EXPENDITURE AUDIT</h4>
            <table className="doc-table">
              <tbody>
                <tr>
                  <td className="doc-label">Recommended Budget:</td>
                  <td className="doc-val">{formatCurrency(financial.recommended_amount)}</td>
                  <td className="doc-label">Sanction Amount (Ceiling):</td>
                  <td className="doc-val"><strong>{formatCurrency(financial.sanction_amount)}</strong></td>
                </tr>
                <tr>
                  <td className="doc-label">Cumulative Disbursed:</td>
                  <td className="doc-val">{formatCurrency(financial.total_expenditure_disbursed)}</td>
                  <td className="doc-label">Utilization Ratio:</td>
                  <td className="doc-val">
                    {financial.utilization_ratio !== null && financial.utilization_ratio !== undefined
                      ? `${(financial.utilization_ratio * 100).toFixed(1)}%`
                      : 'N/A'}
                  </td>
                </tr>
                <tr>
                  <td className="doc-label">Assigned Contractor:</td>
                  <td className="doc-val" colSpan={3}>
                    <strong>{financial.primary_vendor || 'Not assigned / Gram Panchayat'}</strong>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          {/* Forensic Anomaly Flags & Evidence */}
          <div className="doc-section">
            <h4 className="doc-section-title">3. FORENSIC ANOMALY FINDINGS &amp; EMPIRICAL EVIDENCE</h4>
            <div className="doc-risk-banner">
              <div>
                <strong>Assigned Review Priority: </strong>
                <span className={`badge ${risk.risk_tier === 'CRITICAL_REVIEW' ? 'badge-critical' : 'badge-high'}`}>
                  {risk.risk_tier} (Score: {risk.composite_risk_score})
                </span>
              </div>
              <div>
                <strong>Primary Trigger: </strong> {risk.primary_risk_driver || 'Operational Anomaly'}
              </div>
            </div>

            <table className="doc-table doc-evidence-table">
              <thead>
                <tr>
                  <th>Evidence Family</th>
                  <th>Observed Parameter</th>
                  <th>Statutory / Peer Benchmark</th>
                  <th>Forensic Context</th>
                </tr>
              </thead>
              <tbody>
                {evidenceList.length > 0 ? (
                  evidenceList.map((ev, idx) => (
                    <tr key={idx}>
                      <td style={{ fontWeight: 600 }}>{ev.evidence_family}</td>
                      <td>{ev.observed_value}</td>
                      <td className="font-mono" style={{ fontSize: '0.78rem' }}>{ev.threshold_benchmark}</td>
                      <td>{ev.evidence_context}</td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={4} style={{ textAlign: 'center', color: '#64748b' }}>
                      Standard operational baseline. No critical evidence records triggered.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Mandated Field Audit Checklist */}
          <div className="doc-section">
            <h4 className="doc-section-title">4. MANDATED FIELD VERIFICATION CHECKLIST (TO BE SIGNED ON SITE)</h4>
            <div className="doc-checklist">
              <div className="checklist-item">
                <div className="check-box" />
                <div className="check-text">
                  <strong>1. Physical Existence &amp; Asset Geo-Coordinates:</strong> Confirm asset is physically installed at the designated GPS coordinates without substitution.
                </div>
              </div>
              <div className="checklist-item">
                <div className="check-box" />
                <div className="check-text">
                  <strong>2. Measurement Book (MB) Entry Verification:</strong> Inspect MB records and certify that on-site dimensions match quantities billed by contractor.
                </div>
              </div>
              <div className="checklist-item">
                <div className="check-box" />
                <div className="check-text">
                  <strong>3. Geo-Tagged Photographic Upload:</strong> Capture and upload high-resolution photographs displaying scheme mandatory public information plaque.
                </div>
              </div>
              <div className="checklist-item">
                <div className="check-box" />
                <div className="check-text">
                  <strong>4. Anti-Duplication Certification:</strong> Verify that no other government scheme (MGNREGS, PMGSY, State Schemes) funded this specific scope.
                </div>
              </div>
              <div className="checklist-item">
                <div className="check-box" />
                <div className="check-text">
                  <strong>5. Social Audit Sign-off:</strong> Inspect community feedback register and verify Gram Sabha completion certification.
                </div>
              </div>
            </div>
          </div>

          {/* Official Sign-Off Block */}
          <div className="doc-signatures">
            <div className="signature-col">
              <div className="sig-line" />
              <div className="sig-title">Executive Engineer / Technical Officer</div>
              <div className="sig-meta">Implementing Agency / PWD</div>
            </div>
            <div className="signature-col">
              <div className="sig-line" />
              <div className="sig-title">District Planning Officer (DPO)</div>
              <div className="sig-meta">Office of the District Magistrate</div>
            </div>
            <div className="signature-col">
              <div className="sig-line" />
              <div className="sig-title">State / Central Audit Observer</div>
              <div className="sig-meta">MoSPI / CAG Inspection Wing</div>
            </div>
          </div>

          {/* Footer Note */}
          <div className="doc-footer">
            Generated via MPLADS AI Decision-Support Platform. Strictly for administrative inspection triage.
          </div>

        </div>

      </div>
    </div>
  );
}
