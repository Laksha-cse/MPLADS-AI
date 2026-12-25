import React, { useState, useEffect } from 'react';
import { 
  FileSearch, Search, Landmark, IndianRupee, ShieldAlert, Clock, AlertCircle, ArrowRight, ExternalLink, Printer, FileText 
} from 'lucide-react';
import WorkTimeline from '../components/WorkTimeline';
import RiskBadge from '../components/RiskBadge';
import SeverityBadge from '../components/SeverityBadge';
import EvidencePanel from '../components/EvidencePanel';
import LoadingState from '../components/LoadingState';
import ErrorState from '../components/ErrorState';
import WorkIdBadge from '../components/WorkIdBadge';
import AuditNoticeModal from '../components/AuditNoticeModal';
import ForensicRadarAndXAI from '../components/ForensicRadarAndXAI';
import { getWorkDetail } from '../api/works';
import { formatWorkId, formatCurrency } from '../utils/formatters';

export default function WorkInvestigation({ selectedWorkId, onNavigateAlert }) {
  const DEFAULT_WORK_ID = 'WS/MP847/2025-2026/91485';
  const [searchInput, setSearchInput] = useState(selectedWorkId || DEFAULT_WORK_ID);
  const [currentWorkId, setCurrentWorkId] = useState(selectedWorkId || DEFAULT_WORK_ID);
  const [workData, setWorkData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isNoticeOpen, setIsNoticeOpen] = useState(false);

  // Quick switch chips for top audit candidates
  const QUICK_CRITICAL_WORKS = [
    { id: 'WS/MP847/2025-2026/91485', label: '#WRK-91485 (Critical: 87.3)', district: 'Hamirpur, UP' },
    { id: 'WS/MP620/2024-2025/89240', label: '#WRK-89240 (Critical: 86.5)', district: 'Budaun, UP' },
    { id: 'WS/MP412/2024-2025/74102', label: '#WRK-74102 (Critical: 84.1)', district: 'Patna, Bihar' },
    { id: 'WS/MP105/2023-2024/51204', label: '#WRK-51204 (High: 78.4)', district: 'Varanasi, UP' }
  ];

  // Sync with prop change if parent navigates here with another ID
  useEffect(() => {
    if (selectedWorkId && selectedWorkId !== currentWorkId) {
      setSearchInput(selectedWorkId);
      setCurrentWorkId(selectedWorkId);
    }
  }, [selectedWorkId]);

  const loadDossier = async (idToFetch) => {
    if (!idToFetch) return;
    setLoading(true);
    setError(null);
    try {
      const data = await getWorkDetail(idToFetch);
      setWorkData(data);
    } catch (err) {
      console.error('Failed to load work dossier:', err);
      setError(err);
      setWorkData(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDossier(currentWorkId);
  }, [currentWorkId]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    const trimmed = searchInput.trim();
    if (trimmed) {
      setCurrentWorkId(trimmed);
    }
  };

  const handleQuickSelect = (workId) => {
    setSearchInput(workId);
    setCurrentWorkId(workId);
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <FileSearch size={26} color="var(--primary-700)" />
          360° Work Investigation Dossier
        </h1>
        <p className="page-description">
          End-to-end audit ledger covering project identity, timeline milestones, financial disbursements, and empirical anomaly signals.
        </p>
      </div>

      {/* Prominent Search Bar & Quick Candidate Selector */}
      <div className="card" style={{ marginBottom: '24px', padding: '16px 20px' }}>
        <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <div style={{ position: 'relative', flex: 1 }}>
            <input
              type="text"
              className="filter-input"
              style={{ width: '100%', paddingLeft: '36px', fontSize: '0.92rem' }}
              placeholder="Search by Clean Project Code (e.g. 91485 or WRK-91485) or MoSPI Work ID..."
              value={searchInput}
              onChange={(e) => setSearchInput(e.target.value)}
            />
            <Search
              size={18}
              style={{ position: 'absolute', left: '12px', top: '11px', color: 'var(--text-light)' }}
            />
          </div>
          <button type="submit" className="btn btn-primary" style={{ minWidth: '130px' }}>
            Fetch Dossier
          </button>
        </form>

        {/* Quick Triage Chips */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '12px', flexWrap: 'wrap' }}>
          <span style={{ fontSize: '0.74rem', color: 'var(--text-muted)', fontWeight: 600 }}>
            Quick Audit Targets:
          </span>
          {QUICK_CRITICAL_WORKS.map((qw) => (
            <button
              key={qw.id}
              type="button"
              className={`copilot-chip ${currentWorkId === qw.id ? 'active' : ''}`}
              style={{ fontSize: '0.74rem', padding: '3px 9px' }}
              onClick={() => handleQuickSelect(qw.id)}
            >
              {qw.label} <span style={{ opacity: 0.7 }}>({qw.district})</span>
            </button>
          ))}
        </div>
      </div>

      {/* Main Dossier Content */}
      {loading ? (
        <LoadingState message={`Retrieving 360-degree analytical dossier for work ${currentWorkId}...`} />
      ) : error ? (
        <ErrorState
          title="Work ID Not Found"
          message={error.message}
          onRetry={() => loadDossier(currentWorkId)}
        />
      ) : workData ? (
        <div>
          {/* Header Card: Identification & Action Bar */}
          <div className="card" style={{ marginBottom: '20px' }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'flex-start', justifyContent: 'space-between', gap: '16px' }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px', flexWrap: 'wrap' }}>
                  <WorkIdBadge workId={workData.basic_info.work_id} size="lg" showCopy={true} />
                  <RiskBadge tier={workData.risk_info.risk_tier} />
                  <span className="badge badge-neutral font-mono">
                    Score: {Number(workData.risk_info.composite_risk_score).toFixed(1)}/100
                  </span>
                </div>
                <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--primary-900)', maxWidth: '850px', lineHeight: 1.35, marginTop: '6px' }}>
                  {workData.basic_info.work_title || 'MPLADS Development Project'}
                </h2>
                {workData.basic_info.work_description && (
                  <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', marginTop: '6px', maxWidth: '850px' }}>
                    {workData.basic_info.work_description}
                  </p>
                )}
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', alignItems: 'flex-end' }}>
                {/* Print Official Audit Notice Action Button */}
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => setIsNoticeOpen(true)}
                  style={{ display: 'flex', alignItems: 'center', gap: '6px', boxShadow: '0 2px 4px rgba(0,0,0,0.08)' }}
                >
                  <FileText size={15} />
                  Official Audit Memorandum (Print/PDF)
                </button>

                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-light)' }}>Administrative Jurisdiction</div>
                  <div style={{ fontWeight: 600, fontSize: '0.95rem' }}>{workData.basic_info.district}, {workData.basic_info.state}</div>
                  <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                    Constituency: {workData.basic_info.constituency || 'N/A'}
                  </div>
                </div>
              </div>
            </div>

            {/* Sub-identity Metadata Pills */}
            <div style={{
              display: 'flex',
              flexWrap: 'wrap',
              gap: '12px',
              marginTop: '16px',
              paddingTop: '14px',
              borderTop: '1px solid var(--border-color)',
              fontSize: '0.82rem',
              color: 'var(--text-muted)'
            }}>
              <div><strong>MP:</strong> {workData.basic_info.mp_name || 'Not recorded'}</div>
              <div><strong>Chamber:</strong> {workData.basic_info.chamber || 'Lok Sabha / Rajya Sabha'}</div>
              <div><strong>Category:</strong> {workData.basic_info.work_category || 'Infrastructure'}</div>
              <div><strong>Implementing Authority:</strong> {workData.basic_info.authority_designation || workData.basic_info.raw_ida || 'District Authority'}</div>
            </div>
          </div>

          {/* Explainable AI (XAI) Attribution & Forensic Benchmark Radar */}
          <ForensicRadarAndXAI workData={workData} />

          {/* 2-Column Grid: Financial Metrics & Risk Assessment */}
          <div className="grid-2" style={{ marginBottom: '20px' }}>
            {/* Financial Ledger */}
            <div className="card">
              <div className="card-title">
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <IndianRupee size={18} color="var(--primary-700)" />
                  <span>Financial Allocations &amp; Disbursement</span>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '14px' }}>
                <div style={{ background: 'var(--bg-muted)', padding: '12px', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: '0.74rem', color: 'var(--text-light)', textTransform: 'uppercase' }}>Recommended Amount</div>
                  <div className="font-mono" style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--primary-900)', marginTop: '4px' }}>
                    {formatCurrency(workData.financial_info.recommended_amount)}
                  </div>
                </div>

                <div style={{ background: 'var(--bg-muted)', padding: '12px', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: '0.74rem', color: 'var(--text-light)', textTransform: 'uppercase' }}>Sanctioned Budget</div>
                  <div className="font-mono" style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--primary-900)', marginTop: '4px' }}>
                    {formatCurrency(workData.financial_info.sanction_amount)}
                  </div>
                </div>

                <div style={{ background: 'var(--bg-muted)', padding: '12px', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: '0.74rem', color: 'var(--text-light)', textTransform: 'uppercase' }}>Recorded Expenditure</div>
                  <div className="font-mono" style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--primary-900)', marginTop: '4px' }}>
                    {formatCurrency(workData.financial_info.total_expenditure_disbursed)}
                  </div>
                </div>

                <div style={{ background: 'var(--bg-muted)', padding: '12px', borderRadius: 'var(--radius-md)' }}>
                  <div style={{ fontSize: '0.74rem', color: 'var(--text-light)', textTransform: 'uppercase' }}>Fund Utilization</div>
                  <div className="font-mono" style={{ fontSize: '1.25rem', fontWeight: 700, color: 'var(--primary-900)', marginTop: '4px' }}>
                    {workData.financial_info.utilization_ratio !== null && workData.financial_info.utilization_ratio !== undefined
                      ? `${(workData.financial_info.utilization_ratio * 100).toFixed(1)}%`
                      : '0.0%'}
                  </div>
                </div>
              </div>

              <div style={{ marginTop: '14px', fontSize: '0.78rem', color: 'var(--text-light)' }}>
                * All currency figures faithfully represent official portal records. Missing values are displayed as Not Available without synthetic imputation.
              </div>
            </div>

            {/* Risk Assessment Profile */}
            <div className="card">
              <div className="card-title">
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <ShieldAlert size={18} color="var(--critical-solid)" />
                  <span>Analytical Risk Profile (Phase 3F)</span>
                </div>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '8px', borderBottom: '1px solid var(--border-color)' }}>
                  <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Administrative Risk Tier:</span>
                  <RiskBadge tier={workData.risk_info.risk_tier} />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '8px', borderBottom: '1px solid var(--border-color)' }}>
                  <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Observable Evidence Coverage:</span>
                  <span className="font-mono" style={{ fontWeight: 600 }}>{Number(workData.risk_info.evidence_coverage_score).toFixed(0)}%</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '8px', borderBottom: '1px solid var(--border-color)' }}>
                  <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Primary Analytical Driver:</span>
                  <strong style={{ fontSize: '0.85rem', color: 'var(--primary-900)' }}>
                    {workData.risk_info.primary_risk_driver?.replace(/_/g, ' ') || 'STANDARD_BASE'}
                  </strong>
                </div>
                {workData.risk_info.secondary_risk_driver && workData.risk_info.secondary_risk_driver !== 'NONE' && (
                  <div style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '8px', borderBottom: '1px solid var(--border-color)' }}>
                    <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Secondary Compounding Driver:</span>
                    <span style={{ fontSize: '0.85rem' }}>{workData.risk_info.secondary_risk_driver?.replace(/_/g, ' ')}</span>
                  </div>
                )}
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Multi-Signal Escalation:</span>
                  <span className="badge badge-neutral">
                    {workData.risk_info.cross_signal_escalation_flag === 1 ? 'Compound Escalation' : 'Single Family Baseline'}
                  </span>
                </div>
              </div>

              {workData.risk_info.risk_explanation && (
                <div style={{ marginTop: '14px', padding: '10px', background: 'var(--bg-muted)', borderRadius: 'var(--radius-md)', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  <strong>Lineage Note:</strong> {workData.risk_info.risk_explanation}
                </div>
              )}
            </div>
          </div>

          {/* Lifecycle Timeline Card */}
          <div className="card" style={{ marginBottom: '20px' }}>
            <div className="card-title">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Clock size={18} color="var(--primary-700)" />
                <span>Implementation Lifecycle &amp; Duration Progression</span>
              </div>
            </div>
            <WorkTimeline lifecycleInfo={workData.lifecycle_info} />
          </div>

          {/* Associated Alerts Section */}
          <div className="card" style={{ marginBottom: '20px' }}>
            <div className="card-title">
              <span>Associated Decision-Support Alerts ({workData.alerts?.length || 0})</span>
            </div>

            {(!workData.alerts || workData.alerts.length === 0) ? (
              <div style={{ color: 'var(--text-light)', fontStyle: 'italic', padding: '12px' }}>
                No active operational alerts registered for this work record.
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {workData.alerts.map((al, idx) => (
                  <div
                    key={al.alert_id || idx}
                    style={{
                      padding: '14px 16px',
                      border: '1px solid var(--border-color)',
                      borderRadius: 'var(--radius-md)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      backgroundColor: '#ffffff',
                    }}
                  >
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                        <span className="font-mono" style={{ fontWeight: 700, color: 'var(--primary-700)' }}>
                          {al.alert_id}
                        </span>
                        <SeverityBadge severity={al.alert_severity} />
                        <span className="badge badge-neutral">{al.review_priority || 'ROUTINE'}</span>
                      </div>
                      <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>
                        {al.alert_type?.replace(/_/g, ' ')}
                      </div>
                      {al.alert_summary && (
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                          {al.alert_summary}
                        </div>
                      )}
                    </div>

                    <button
                      className="btn btn-secondary btn-sm"
                      onClick={() => onNavigateAlert && onNavigateAlert(al.alert_id)}
                      title="Inspect full alert dossier, evidence and actions"
                    >
                      Inspect Alert
                      <ArrowRight size={13} />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Granular Supporting Evidence */}
          {workData.evidence && workData.evidence.length > 0 && (
            <div className="card">
              <div className="card-title">
                <span>Granular Empirical Evidence Items ({workData.evidence.length})</span>
              </div>
              <EvidencePanel evidence={workData.evidence} />
            </div>
          )}

          {/* Official CAG / MoSPI Audit Notice Modal */}
          <AuditNoticeModal
            isOpen={isNoticeOpen}
            onClose={() => setIsNoticeOpen(false)}
            workData={workData}
          />
        </div>
      ) : null}
    </div>
  );
}
