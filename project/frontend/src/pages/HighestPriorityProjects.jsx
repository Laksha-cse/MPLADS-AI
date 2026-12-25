import React, { useState, useEffect } from 'react';
import { 
  Target, 
  ShieldAlert, 
  Filter, 
  RotateCcw, 
  ArrowRight, 
  FileText, 
  CheckCircle2, 
  AlertTriangle,
  Sparkles,
  Download
} from 'lucide-react';
import { getPriorityQueue } from '../api/priority';
import WorkIdBadge from '../components/WorkIdBadge';
import RiskBadge from '../components/RiskBadge';
import StatCard from '../components/StatCard';
import Pagination from '../components/Pagination';
import LoadingState from '../components/LoadingState';
import ErrorState from '../components/ErrorState';
import AuditNoticeModal from '../components/AuditNoticeModal';
import { formatReviewPriority } from '../utils/formatters';

export default function HighestPriorityProjects({ onNavigateWork }) {
  const [works, setWorks] = useState([]);
  const [totalCount, setTotalCount] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(15);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [stateFilter, setStateFilter] = useState('');
  const [noticeWork, setNoticeWork] = useState(null);

  const loadData = async (targetPage = page, targetPageSize = pageSize) => {
    setLoading(true);
    setError(null);
    try {
      const data = await getPriorityQueue({ page: targetPage, pageSize: targetPageSize });
      setWorks(data.items || []);
      setTotalCount(data.total || 0);
      setTotalPages(data.total_pages || 1);
      setPage(data.page || targetPage);
    } catch (err) {
      console.error('Failed to load highest priority projects:', err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData(1, pageSize);
  }, [pageSize]);

  const handlePageChange = (newPage) => {
    loadData(newPage, pageSize);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  // Derive unique states for filtering
  const statesInBatch = Array.from(new Set(works.map(w => w.state).filter(Boolean))).sort();

  // Filtered list
  const filteredWorks = stateFilter
    ? works.filter(w => w.state === stateFilter)
    : works;

  return (
    <div>
      {/* Page Header */}
      <div className="page-header" style={{ marginBottom: '20px' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '6px' }}>
            <div style={{
              width: '36px',
              height: '36px',
              borderRadius: '10px',
              background: 'linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 4px 12px rgba(79, 70, 229, 0.25)'
            }}>
              <Target size={20} color="#ffffff" />
            </div>
            <h1 className="page-title" style={{ margin: 0 }}>Highest-Priority Projects</h1>
          </div>
          <p className="page-description" style={{ margin: 0 }}>
            Dedicated administrative triage queue of top-ranked anomalous works requiring immediate supervisory inspection and verification.
          </p>
        </div>
      </div>

      {/* KPI Highlight Strip in Single Row Grid */}
      <div className="stat-grid" style={{ marginBottom: '20px' }}>
        <StatCard
          label="Priority Triage Pool"
          value={totalCount.toLocaleString()}
          subtext="Total prioritized projects nationwide"
          icon={ShieldAlert}
          tone="critical"
        />
        <StatCard
          label="Peak Anomaly Score"
          value="87.3 / 100"
          subtext="Compound multi-signal severity"
          icon={AlertTriangle}
          tone="high"
        />
        <StatCard
          label="Lead Signal Pattern"
          value="Delay + Duplicate"
          subtext="3 independent evidence families"
          icon={Sparkles}
          tone="medium"
        />
        <StatCard
          label="Administrative Status"
          value="Triage Active"
          subtext="MoSPI automated operational queue"
          icon={CheckCircle2}
          tone="low"
        />
      </div>

      {/* Filter and Control Bar */}
      <div className="card" style={{ padding: '14px 20px', marginBottom: '20px' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '14px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flexWrap: 'wrap' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: '#4338ca', fontSize: '0.82rem', fontWeight: 600 }}>
              <Filter size={15} />
              <span>Filter by State:</span>
            </div>
            <select
              value={stateFilter}
              onChange={(e) => setStateFilter(e.target.value)}
              className="select"
              style={{ minWidth: '180px', padding: '6px 12px', fontSize: '0.85rem' }}
            >
              <option value="">All States in Batch ({statesInBatch.length})</option>
              {statesInBatch.map(s => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>

            {stateFilter && (
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => setStateFilter('')}
                title="Clear filter"
              >
                <RotateCcw size={12} /> Clear Filter
              </button>
            )}
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <span style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
              Showing {filteredWorks.length} of {totalCount} works
            </span>
            <select
              value={pageSize}
              onChange={(e) => setPageSize(Number(e.target.value))}
              className="select"
              style={{ width: '110px', padding: '6px 10px', fontSize: '0.85rem' }}
            >
              <option value={10}>10 / page</option>
              <option value={15}>15 / page</option>
              <option value={25}>25 / page</option>
              <option value={50}>50 / page</option>
            </select>
          </div>
        </div>
      </div>

      {/* Main Table Container */}
      <div className="card" style={{ marginBottom: '24px' }}>
        {loading ? (
          <LoadingState message="Retrieving prioritized works queue..." />
        ) : error ? (
          <ErrorState message={error.message} onRetry={() => loadData(page, pageSize)} />
        ) : filteredWorks.length === 0 ? (
          <div style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>
            No works match the selected filter.
          </div>
        ) : (
          <div className="table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th style={{ width: '60px', textAlign: 'center' }}>Rank</th>
                  <th style={{ minWidth: '150px' }}>Work ID</th>
                  <th style={{ minWidth: '220px' }}>Work Description</th>
                  <th style={{ minWidth: '160px' }}>State &amp; District</th>
                  <th style={{ width: '130px' }}>Risk Tier</th>
                  <th style={{ width: '110px' }}>Risk Score</th>
                  <th style={{ width: '150px' }}>Urgency</th>
                  <th style={{ width: '140px', textAlign: 'right' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredWorks.map((item, idx) => {
                  const rankNum = item.priority_rank || (page - 1) * pageSize + idx + 1;
                  const priorityInfo = formatReviewPriority(item.review_priority);
                  return (
                    <tr key={item.work_id || idx}>
                      <td className="font-mono" style={{ textAlign: 'center', fontWeight: 700, color: 'var(--primary-700)', fontSize: '0.85rem' }}>
                        #{rankNum}
                      </td>
                      <td>
                        <WorkIdBadge 
                          workId={item.work_id} 
                          onClick={onNavigateWork} 
                          size="sm" 
                        />
                      </td>
                      <td style={{ maxWidth: '280px' }}>
                        <div 
                          style={{ 
                            fontWeight: 500, 
                            color: 'var(--text-main)', 
                            whiteSpace: 'nowrap', 
                            overflow: 'hidden', 
                            textOverflow: 'ellipsis' 
                          }}
                          title={item.work_title || 'MPLADS Development Project'}
                        >
                          {item.work_title || 'MPLADS Development Project'}
                        </div>
                        {item.mp_name && (
                          <div style={{ fontSize: '0.72rem', color: '#64748b', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                            {item.mp_name} {item.chamber ? `(${item.chamber})` : ''}
                          </div>
                        )}
                      </td>
                      <td style={{ whiteSpace: 'nowrap', fontSize: '0.85rem' }}>
                        <div style={{ fontWeight: 600, color: '#334155' }}>{item.district}</div>
                        <div style={{ fontSize: '0.74rem', color: '#64748b' }}>{item.state}</div>
                      </td>
                      <td>
                        <RiskBadge tier={item.risk_tier} />
                      </td>
                      <td className="font-mono">
                        <span style={{ whiteSpace: 'nowrap', fontWeight: 700, color: '#1e1b4b' }}>
                          {Number(item.risk_score).toFixed(1)}{' '}
                          <span style={{ fontSize: '0.75rem', color: '#64748b', fontWeight: 500 }}>/ 100</span>
                        </span>
                      </td>
                      <td>
                        <span className={`badge-urgency ${priorityInfo.tier}`}>
                          {priorityInfo.label}
                        </span>
                      </td>
                      <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                          <button
                            type="button"
                            className="btn btn-secondary btn-sm"
                            onClick={() => setNoticeWork(item)}
                            title="Generate Printable CAG/MoSPI Audit Notice"
                            style={{ padding: '4px 8px', fontSize: '0.75rem' }}
                          >
                            <FileText size={12} /> Notice
                          </button>
                          <button
                            type="button"
                            className="btn btn-primary btn-sm"
                            onClick={() => onNavigateWork && onNavigateWork(item.work_id)}
                            title="Open full 360-degree work dossier"
                            style={{ padding: '4px 10px', fontSize: '0.75rem' }}
                          >
                            Dossier <ArrowRight size={12} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination Controls */}
        {!loading && !error && totalPages > 1 && (
          <div style={{ padding: '16px 20px', borderTop: '1px solid #ede9fe' }}>
            <Pagination
              page={page}
              pageSize={pageSize}
              total={totalCount}
              onPageChange={handlePageChange}
            />
          </div>
        )}
      </div>

      {/* Audit Notice Modal if triggered */}
      {noticeWork && (
        <AuditNoticeModal
          workId={noticeWork.work_id}
          workData={noticeWork}
          onClose={() => setNoticeWork(null)}
        />
      )}
    </div>
  );
}
