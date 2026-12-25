import React, { useState, useEffect } from 'react';
import { ShieldAlert, Filter, RotateCcw, ArrowRight, BellRing, Eye } from 'lucide-react';
import RiskBadge from '../components/RiskBadge';
import WorkIdBadge from '../components/WorkIdBadge';
import Pagination from '../components/Pagination';
import LoadingState from '../components/LoadingState';
import ErrorState from '../components/ErrorState';
import EmptyState from '../components/EmptyState';
import { getWorks } from '../api/works';
import { getStateSummaries } from '../api/summaries';

export default function RiskMonitoring({ onNavigateWork, initialTier = null }) {
  const [works, setWorks] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // States list for dropdown
  const [statesList, setStatesList] = useState([]);

  // Filter state
  const [filters, setFilters] = useState({
    state: '',
    district: '',
    status: '',
    riskTier: initialTier || '',
    hasAlerts: '',
  });

  // Load available states once
  useEffect(() => {
    getStateSummaries()
      .then((data) => setStatesList((data || []).map((s) => s.state)))
      .catch((err) => console.warn('Could not load states list:', err));
  }, []);

  // Fetch works when page, pageSize, or filters change
  const fetchWorks = async () => {
    setLoading(true);
    setError(null);
    try {
      const resp = await getWorks({
        page,
        pageSize,
        state: filters.state || null,
        district: filters.district || null,
        status: filters.status || null,
        riskTier: filters.riskTier || null,
        hasAlerts: filters.hasAlerts === 'true' ? true : filters.hasAlerts === 'false' ? false : null,
      });

      setWorks(resp.items || []);
      setTotal(resp.total || 0);
    } catch (err) {
      console.error('Error fetching works list:', err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWorks();
  }, [page, pageSize, filters]);

  const handleFilterChange = (key, val) => {
    setPage(1);
    setFilters((prev) => ({ ...prev, [key]: val }));
  };

  const handleResetFilters = () => {
    setPage(1);
    setFilters({
      state: '',
      district: '',
      status: '',
      riskTier: '',
      hasAlerts: '',
    });
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <ShieldAlert size={26} color="var(--primary-700)" />
          Risk Monitoring &amp; Surveillance Ledger
        </h1>
        <p className="page-description">
          Multi-dimensional risk screening of 25,041 MPLADS development works. Filter by jurisdiction, status, and administrative tier.
        </p>
      </div>

      {/* Filter Bar */}
      <div className="filter-bar">
        <div className="filter-group">
          <label className="filter-label">State / UT</label>
          <select
            className="filter-select"
            value={filters.state}
            onChange={(e) => handleFilterChange('state', e.target.value)}
          >
            <option value="">All States / UTs</option>
            {statesList.map((st) => (
              <option key={st} value={st}>{st}</option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">District</label>
          <input
            type="text"
            className="filter-input"
            placeholder="Search district..."
            value={filters.district}
            onChange={(e) => handleFilterChange('district', e.target.value)}
          />
        </div>

        <div className="filter-group">
          <label className="filter-label">Portal Status</label>
          <select
            className="filter-select"
            value={filters.status}
            onChange={(e) => handleFilterChange('status', e.target.value)}
          >
            <option value="">All Statuses</option>
            <option value="RECOMMENDED">RECOMMENDED</option>
            <option value="SANCTIONED">SANCTIONED</option>
            <option value="COMPLETED">COMPLETED</option>
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">Risk Tier</label>
          <select
            className="filter-select"
            value={filters.riskTier}
            onChange={(e) => handleFilterChange('riskTier', e.target.value)}
          >
            <option value="">All Risk Tiers</option>
            <option value="CRITICAL_REVIEW">Critical Review</option>
            <option value="HIGH_REVIEW">High Review</option>
            <option value="MEDIUM_REVIEW">Medium Review</option>
            <option value="LOW_REVIEW">Low Review</option>
            <option value="STANDARD_REVIEW">Standard Review</option>
            <option value="INSUFFICIENT_EVIDENCE">Insufficient Evidence</option>
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">Alerts Presence</label>
          <select
            className="filter-select"
            value={filters.hasAlerts}
            onChange={(e) => handleFilterChange('hasAlerts', e.target.value)}
          >
            <option value="">All Works</option>
            <option value="true">Flagged with Alerts</option>
            <option value="false">Zero Active Alerts</option>
          </select>
        </div>

        <div className="filter-group">
          <label className="filter-label">Page Size</label>
          <select
            className="filter-select"
            style={{ minWidth: '90px' }}
            value={pageSize}
            onChange={(e) => {
              setPageSize(Number(e.target.value));
              setPage(1);
            }}
          >
            <option value={10}>10</option>
            <option value={25}>25</option>
            <option value={50}>50</option>
          </select>
        </div>

        <div style={{ marginLeft: 'auto', alignSelf: 'flex-end' }}>
          <button className="btn btn-secondary" onClick={handleResetFilters}>
            <RotateCcw size={14} />
            Reset
          </button>
        </div>
      </div>

      {/* Content Rendering */}
      {loading ? (
        <LoadingState message="Querying MPLADS Works database via server-side filters..." />
      ) : error ? (
        <ErrorState message={error.message} onRetry={fetchWorks} />
      ) : works.length === 0 ? (
        <EmptyState
          title="No Works Match Selected Filters"
          message="Adjust or clear your filter criteria to inspect records."
          onClearFilters={handleResetFilters}
        />
      ) : (
        <div className="card" style={{ padding: 0 }}>
          <div className="table-container" style={{ border: 'none' }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Work ID</th>
                  <th>Work Scope / Title</th>
                  <th>Jurisdiction</th>
                  <th>Status</th>
                  <th>Risk Tier</th>
                  <th>Score</th>
                  <th>Evidence Coverage</th>
                  <th>Primary Driver</th>
                  <th>Alerts</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {works.map((w) => (
                  <tr key={w.work_id}>
                    <td>
                      <WorkIdBadge workId={w.work_id} onClick={onNavigateWork} size="sm" />
                    </td>
                    <td style={{ maxWidth: '280px' }}>
                      <div style={{ fontWeight: 500, color: 'var(--text-main)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                        {w.work_title || 'MPLADS Development Work'}
                      </div>
                      <div style={{ fontSize: '0.74rem', color: 'var(--text-light)', marginTop: '2px' }}>
                        {w.mp_name ? `MP: ${w.mp_name} (${w.chamber || 'Parliament'})` : 'Category: ' + (w.work_category || 'Infrastructure')}
                      </div>
                    </td>
                    <td>
                      <div style={{ fontWeight: 500 }}>{w.district}</div>
                      <div style={{ fontSize: '0.74rem', color: 'var(--text-light)' }}>{w.state}</div>
                    </td>
                    <td>
                      <span className="badge badge-neutral" style={{ fontSize: '0.72rem' }}>
                        {w.current_work_status || w.lifecycle_stage || 'RECORDED'}
                      </span>
                    </td>
                    <td>
                      <RiskBadge tier={w.risk_tier} />
                    </td>
                    <td className="font-mono" style={{ fontWeight: 600 }}>
                      {Number(w.risk_score).toFixed(1)}
                    </td>
                    <td className="font-mono" style={{ fontSize: '0.8rem' }}>
                      {Number(w.evidence_coverage).toFixed(0)}%
                    </td>
                    <td style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                      {w.primary_risk_driver ? w.primary_risk_driver.replace(/_/g, ' ') : '—'}
                    </td>
                    <td>
                      {w.alert_status && w.alert_status !== 'NO_ALERT' ? (
                        <span className="badge badge-medium" style={{ fontSize: '0.7rem' }}>
                          <BellRing size={11} /> Flagged
                        </span>
                      ) : (
                        <span style={{ color: 'var(--text-light)', fontSize: '0.78rem' }}>None</span>
                      )}
                    </td>
                    <td>
                      <button
                        className="btn btn-primary btn-sm"
                        onClick={() => onNavigateWork && onNavigateWork(w.work_id)}
                        title="View 360-degree investigation dossier"
                      >
                        <Eye size={13} />
                        Dossier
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
    </div>
  );
}
