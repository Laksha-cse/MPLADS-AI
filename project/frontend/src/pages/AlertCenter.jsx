import React, { useState, useEffect } from 'react';
import { 
  BellRing, Filter, RotateCcw, X, ArrowRight, Shield, AlertTriangle, FileText, CheckCircle2 
} from 'lucide-react';
import SeverityBadge from '../components/SeverityBadge';
import RiskBadge from '../components/RiskBadge';
import WorkIdBadge from '../components/WorkIdBadge';
import EvidencePanel from '../components/EvidencePanel';
import ActionPanel from '../components/ActionPanel';
import Pagination from '../components/Pagination';
import LoadingState from '../components/LoadingState';
import ErrorState from '../components/ErrorState';
import EmptyState from '../components/EmptyState';
import { getAlerts, getAlertDetail, getAlertEvidence, getAlertActions } from '../api/alerts';
import { getAlertTypeSummaries, getStateSummaries } from '../api/summaries';

export default function AlertCenter({ onNavigateWork, initialAlertId = null }) {
  const [alerts, setAlerts] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Filter options
  const [alertTypeList, setAlertTypeList] = useState([]);
  const [statesList, setStatesList] = useState([]);

  // Active filters
  const [filters, setFilters] = useState({
    severity: '',
    alertType: '',
    actionUrgency: '',
    state: '',
    district: '',
    workId: '',
  });

  // Selected Alert for Detail Drawer
  const [selectedAlertId, setSelectedAlertId] = useState(initialAlertId);
  const [selectedDetail, setSelectedDetail] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState(null);

  // Load dropdown lists on mount
  useEffect(() => {
    Promise.all([getAlertTypeSummaries(), getStateSummaries()])
      .then(([types, states]) => {
        setAlertTypeList((types || []).map((t) => t.alert_type));
        setStatesList((states || []).map((s) => s.state));
      })
      .catch((err) => console.warn('Could not load alert metadata:', err));
  }, []);

  // Fetch alerts list
  const fetchAlerts = async () => {
    setLoading(true);
    setError(null);
    try {
      const resp = await getAlerts({
        page,
        pageSize,
        severity: filters.severity || null,
        alertType: filters.alertType || null,
        actionUrgency: filters.actionUrgency || null,
        state: filters.state || null,
        district: filters.district || null,
        workId: filters.workId || null,
      });

      setAlerts(resp.items || []);
      setTotal(resp.total || 0);
    } catch (err) {
      console.error('Error fetching alerts:', err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
  }, [page, pageSize, filters]);

  // Load detail whenever selectedAlertId changes
  useEffect(() => {
    if (!selectedAlertId) {
      setSelectedDetail(null);
      return;
    }

    const loadAlertDetail = async () => {
      setDetailLoading(true);
      setDetailError(null);
      try {
        const [detailData, evidenceData, actionData] = await Promise.all([
          getAlertDetail(selectedAlertId),
          getAlertEvidence(selectedAlertId).catch(() => []),
          getAlertActions(selectedAlertId).catch(() => []),
        ]);

        setSelectedDetail({
          ...detailData,
          evidence: evidenceData && evidenceData.length > 0 ? evidenceData : (detailData.evidence || []),
          recommended_actions: actionData && actionData.length > 0 ? actionData : (detailData.recommended_actions || []),
        });
      } catch (err) {
        console.error('Failed to load alert detail:', err);
        setDetailError(err);
      } finally {
        setDetailLoading(false);
      }
    };

    loadAlertDetail();
  }, [selectedAlertId]);

  const handleFilterChange = (key, val) => {
    setPage(1);
    setFilters((prev) => ({ ...prev, [key]: val }));
  };

  const handleResetFilters = () => {
    setPage(1);
    setFilters({
      severity: '',
      alertType: '',
      actionUrgency: '',
      state: '',
      district: '',
      workId: '',
    });
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <BellRing size={26} color="var(--primary-700)" />
          Alert Center &amp; Evidence Triage
        </h1>
        <p className="page-description">
          Operational inventory of 16,849 explainable decision-support alerts. Inspect underlying empirical evidence and assigned actions.
        </p>
      </div>

      {/* Filter Bar */}
      <div className="filter-bar">
        <div className="filter-group">
          <label className="filter-label">Alert Severity</label>
          <select
            className="filter-select"
            value={filters.severity}
            onChange={(e) => handleFilterChange('severity', e.target.value)}
          >
            <option value="">All Severities</option>
            <option value="CRITICAL_ALERT">Critical Alert</option>
            <option value="HIGH_ALERT">High Alert</option>
            <option value="MEDIUM_ALERT">Medium Alert</option>
            <option value="LOW_ALERT">Low Alert</option>
            <option value="INFORMATIONAL">Informational</option>
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">Alert Archetype</label>
          <select
            className="filter-select"
            style={{ maxWidth: '220px' }}
            value={filters.alertType}
            onChange={(e) => handleFilterChange('alertType', e.target.value)}
          >
            <option value="">All 17 Alert Archetypes</option>
            {alertTypeList.map((type) => (
              <option key={type} value={type}>{type.replace(/_/g, ' ')}</option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">Action Urgency</label>
          <select
            className="filter-select"
            value={filters.actionUrgency}
            onChange={(e) => handleFilterChange('actionUrgency', e.target.value)}
          >
            <option value="">All Urgencies</option>
            <option value="IMMEDIATE">IMMEDIATE</option>
            <option value="HIGH">HIGH</option>
            <option value="ROUTINE">ROUTINE</option>
            <option value="INFORMATIONAL">INFORMATIONAL</option>
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">State / UT</label>
          <select
            className="filter-select"
            value={filters.state}
            onChange={(e) => handleFilterChange('state', e.target.value)}
          >
            <option value="">All States</option>
            {statesList.map((st) => (
              <option key={st} value={st}>{st}</option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">Filter Work ID</label>
          <input
            type="text"
            className="filter-input"
            placeholder="e.g. WS/MP847..."
            value={filters.workId}
            onChange={(e) => handleFilterChange('workId', e.target.value)}
          />
        </div>

        <div style={{ marginLeft: 'auto', alignSelf: 'flex-end' }}>
          <button className="btn btn-secondary" onClick={handleResetFilters}>
            <RotateCcw size={14} />
            Reset
          </button>
        </div>
      </div>

      {/* Main Alert List */}
      {loading ? (
        <LoadingState message="Fetching decision-support alerts from repository..." />
      ) : error ? (
        <ErrorState message={error.message} onRetry={fetchAlerts} />
      ) : alerts.length === 0 ? (
        <EmptyState
          title="No Alerts Match Selected Criteria"
          message="Adjust or clear filters to view alert records."
          onClearFilters={handleResetFilters}
        />
      ) : (
        <div className="card" style={{ padding: 0 }}>
          <div className="table-container" style={{ border: 'none' }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Alert ID</th>
                  <th>Work ID</th>
                  <th>Severity</th>
                  <th>Alert Category</th>
                  <th>Jurisdiction</th>
                  <th>Urgency</th>
                  <th>Rank</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {alerts.map((al) => (
                  <tr key={al.alert_id}>
                    <td className="font-mono" style={{ fontWeight: 700, color: 'var(--primary-700)' }}>
                      {al.alert_id}
                    </td>
                    <td>
                      <WorkIdBadge workId={al.work_id} onClick={onNavigateWork} size="sm" />
                    </td>
                    <td>
                      <SeverityBadge severity={al.alert_severity} />
                    </td>
                    <td>
                      <div style={{ fontWeight: 600, fontSize: '0.86rem' }}>
                        {al.alert_type?.replace(/_/g, ' ')}
                      </div>
                      <div style={{ fontSize: '0.74rem', color: 'var(--text-light)', maxWidth: '340px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                        {al.alert_summary}
                      </div>
                    </td>
                    <td>
                      <div>{al.district}</div>
                      <div style={{ fontSize: '0.72rem', color: 'var(--text-light)' }}>{al.state}</div>
                    </td>
                    <td>
                      <span className={`badge ${al.review_priority === 'IMMEDIATE' ? 'badge-critical' : 'badge-neutral'}`}>
                        {al.review_priority || 'ROUTINE'}
                      </span>
                    </td>
                    <td className="font-mono" style={{ fontSize: '0.8rem' }}>
                      #{al.priority_rank}
                    </td>
                    <td>
                      <button
                        className="btn btn-primary btn-sm"
                        onClick={() => setSelectedAlertId(al.alert_id)}
                        title="Open alert detail drawer"
                      >
                        Inspect
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <Pagination
            page={page}
            pageSize={pageSize}
            total={total}
            onPageChange={(newPage) => setPage(newPage)}
          />
        </div>
      )}

      {/* Slide-over Detail Drawer */}
      {selectedAlertId && (
        <div className="panel-backdrop" onClick={() => setSelectedAlertId(null)}>
          <div className="slide-panel" onClick={(e) => e.stopPropagation()}>
            <div className="panel-header">
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <span className="font-mono" style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--primary-700)' }}>
                    {selectedAlertId}
                  </span>
                  {selectedDetail && <SeverityBadge severity={selectedDetail.alert_severity} />}
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-light)', marginTop: '2px' }}>
                  Alert Review Dossier &amp; Empirical Evidence
                </div>
              </div>
              <button 
                className="btn btn-secondary btn-sm"
                onClick={() => setSelectedAlertId(null)}
                aria-label="Close panel"
              >
                <X size={16} />
              </button>
            </div>

            <div className="panel-body">
              {detailLoading ? (
                <LoadingState message="Retrieving empirical evidence and action directives..." />
              ) : detailError ? (
                <ErrorState message={detailError.message} />
              ) : selectedDetail ? (
                <div>
                  {/* Alert Overview Banner */}
                  <div style={{ marginBottom: '20px', padding: '16px', background: 'var(--bg-muted)', borderRadius: 'var(--radius-md)' }}>
                    <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--primary-900)', marginBottom: '6px' }}>
                      {selectedDetail.alert_type?.replace(/_/g, ' ')}
                    </h3>
                    <p style={{ fontSize: '0.88rem', color: 'var(--text-main)', lineHeight: 1.5 }}>
                      {selectedDetail.alert_summary}
                    </p>

                    <div style={{ marginTop: '12px', display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '10px' }}>
                      <WorkIdBadge workId={selectedDetail.work_id} onClick={onNavigateWork} size="sm" />
                      <span className="badge badge-neutral">Priority Rank: <strong>#{selectedDetail.priority_rank}</strong></span>
                      <span className="badge badge-neutral">Urgency: <strong>{selectedDetail.review_priority}</strong></span>
                      {selectedDetail.risk_tier && <RiskBadge tier={selectedDetail.risk_tier} />}
                    </div>
                  </div>

                  {/* Why Flagged Narrative */}
                  {selectedDetail.why_flagged && (
                    <div style={{ marginBottom: '22px' }}>
                      <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--primary-900)', marginBottom: '6px', textTransform: 'uppercase', letterSpacing: '0.03em' }}>
                        Why This Was Flagged
                      </h4>
                      <div style={{ fontSize: '0.86rem', color: 'var(--text-muted)', background: '#ffffff', padding: '12px', border: '1px solid var(--border-color)', borderRadius: 'var(--radius-md)', lineHeight: 1.5 }}>
                        {selectedDetail.why_flagged}
                      </div>
                    </div>
                  )}

                  {/* Itemized Evidence Section */}
                  <div style={{ marginBottom: '24px' }}>
                    <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--primary-900)', marginBottom: '10px', textTransform: 'uppercase', letterSpacing: '0.03em' }}>
                      Supporting Empirical Evidence ({selectedDetail.evidence?.length || 0} Records)
                    </h4>
                    <EvidencePanel evidence={selectedDetail.evidence} />
                  </div>

                  {/* Action Directives Section */}
                  <div style={{ marginBottom: '24px' }}>
                    <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--primary-900)', marginBottom: '10px', textTransform: 'uppercase', letterSpacing: '0.03em' }}>
                      Recommended Administrative Directives ({selectedDetail.recommended_actions?.length || 0} Steps)
                    </h4>
                    <ActionPanel actions={selectedDetail.recommended_actions} />
                  </div>
                </div>
              ) : null}
            </div>

            <div className="panel-footer">
              {selectedDetail?.work_id && onNavigateWork && (
                <button
                  className="btn btn-primary"
                  onClick={() => {
                    const wid = selectedDetail.work_id;
                    setSelectedAlertId(null);
                    onNavigateWork(wid);
                  }}
                >
                  Inspect Full Work Dossier
                  <ArrowRight size={15} />
                </button>
              )}
              <button className="btn btn-secondary" onClick={() => setSelectedAlertId(null)}>
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
