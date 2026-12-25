import React, { useState, useEffect } from 'react';
import { Search, Building, BellRing, ArrowRight, AlertCircle } from 'lucide-react';
import RiskBadge from '../components/RiskBadge';
import SeverityBadge from '../components/SeverityBadge';
import WorkIdBadge from '../components/WorkIdBadge';
import LoadingState from '../components/LoadingState';
import ErrorState from '../components/ErrorState';
import EmptyState from '../components/EmptyState';
import { searchEntities } from '../api/search';

export default function SearchResults({ initialQuery = '', onNavigateWork, onNavigateAlert }) {
  const [searchTerm, setSearchTerm] = useState(initialQuery || '');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const executeSearch = async (q) => {
    if (!q || q.trim().length < 2) return;
    setLoading(true);
    setError(null);
    try {
      const data = await searchEntities(q.trim(), 25);
      setResults(data);
    } catch (err) {
      console.error('Search query failed:', err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (initialQuery && initialQuery.trim().length >= 2) {
      setSearchTerm(initialQuery);
      executeSearch(initialQuery);
    }
  }, [initialQuery]);

  const handleSubmit = (e) => {
    e.preventDefault();
    executeSearch(searchTerm);
  };

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <Search size={26} color="var(--primary-700)" />
          Global Search &amp; Cross-Entity Lookup
        </h1>
        <p className="page-description">
          Fast indexed search across 25,041 MPLADS work titles, identifiers, districts, MPs, and active alert archetypes.
        </p>
      </div>

      {/* Search Input Bar */}
      <div className="card" style={{ marginBottom: '24px', padding: '16px 20px' }}>
        <form onSubmit={handleSubmit} style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <div style={{ position: 'relative', flex: 1 }}>
            <input
              type="text"
              className="filter-input"
              style={{ width: '100%', paddingLeft: '36px', fontSize: '0.92rem' }}
              placeholder="Search by Work ID, Alert ID, District, MP, or keyword (min 2 chars)..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            <Search
              size={18}
              style={{ position: 'absolute', left: '12px', top: '11px', color: 'var(--text-light)' }}
            />
          </div>
          <button 
            type="submit" 
            className="btn btn-primary"
            disabled={searchTerm.trim().length < 2}
            style={{ minWidth: '120px' }}
          >
            Search
          </button>
        </form>
        {searchTerm.trim().length > 0 && searchTerm.trim().length < 2 && (
          <div style={{ fontSize: '0.78rem', color: 'var(--critical-solid)', marginTop: '6px' }}>
            * Minimum query length is 2 characters.
          </div>
        )}
      </div>

      {/* Content Rendering */}
      {loading ? (
        <LoadingState message={`Searching analytical ledger for "${searchTerm}"...`} />
      ) : error ? (
        <ErrorState message={error.message} onRetry={() => executeSearch(searchTerm)} />
      ) : results ? (
        <div>
          <div style={{ marginBottom: '16px', fontSize: '0.9rem', color: 'var(--text-muted)' }}>
            Found <strong>{results.total_works_found} works</strong> and <strong>{results.total_alerts_found} alerts</strong> matching "{results.query}".
          </div>

          {/* Works Results */}
          <div className="card" style={{ marginBottom: '24px' }}>
            <div className="card-title">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Building size={18} color="var(--primary-700)" />
                <span>Matching Works ({results.total_works_found})</span>
              </div>
            </div>

            {results.works.length === 0 ? (
              <div style={{ color: 'var(--text-light)', fontStyle: 'italic', padding: '12px' }}>
                No matching works found.
              </div>
            ) : (
              <div className="table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Work ID</th>
                      <th>Work Title</th>
                      <th>Location</th>
                      <th>Risk Tier</th>
                      <th>Score</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {results.works.map((w) => (
                      <tr key={w.work_id}>
                        <td>
                          <WorkIdBadge workId={w.work_id} onClick={onNavigateWork} size="sm" />
                        </td>
                        <td style={{ maxWidth: '320px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                          {w.work_title || 'MPLADS Work'}
                        </td>
                        <td>{w.district_name || w.district}, {w.state_name || w.state}</td>
                        <td><RiskBadge tier={w.risk_tier} /></td>
                        <td className="font-mono">
                          {w.risk_score !== undefined ? `${Number(w.risk_score).toFixed(1)}/100` : '—'}
                        </td>
                        <td>
                          <button
                            className="btn btn-primary btn-sm"
                            onClick={() => onNavigateWork && onNavigateWork(w.work_id)}
                          >
                            Dossier
                            <ArrowRight size={13} />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Alerts Results */}
          <div className="card">
            <div className="card-title">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <BellRing size={18} color="var(--high-solid)" />
                <span>Matching Alerts ({results.total_alerts_found})</span>
              </div>
            </div>

            {results.alerts.length === 0 ? (
              <div style={{ color: 'var(--text-light)', fontStyle: 'italic', padding: '12px' }}>
                No matching alerts found.
              </div>
            ) : (
              <div className="table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Alert ID</th>
                      <th>Work ID</th>
                      <th>Alert Type</th>
                      <th>Severity</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {results.alerts.map((al) => (
                      <tr key={al.alert_id}>
                        <td className="font-mono" style={{ fontWeight: 700, color: 'var(--primary-700)' }}>
                          {al.alert_id}
                        </td>
                        <td>
                          <WorkIdBadge workId={al.work_id} onClick={onNavigateWork} size="sm" />
                        </td>
                        <td style={{ fontWeight: 500 }}>{al.alert_type?.replace(/_/g, ' ')}</td>
                        <td><SeverityBadge severity={al.alert_severity || al.severity} /></td>
                        <td>
                          <button
                            className="btn btn-secondary btn-sm"
                            onClick={() => onNavigateAlert && onNavigateAlert(al.alert_id)}
                          >
                            Inspect Alert
                            <ArrowRight size={13} />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      ) : (
        <div className="card" style={{ padding: '40px 20px', textAlign: 'center', color: 'var(--text-muted)' }}>
          Enter a search keyword above to explore works and alert ledgers.
        </div>
      )}
    </div>
  );
}
