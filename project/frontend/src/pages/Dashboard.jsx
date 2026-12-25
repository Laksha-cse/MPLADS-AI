import React, { useState, useEffect } from 'react';
import { 
  BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend 
} from 'recharts';
import { 
  Building2, 
  BellRing, 
  AlertTriangle, 
  ShieldAlert, 
  CheckCircle, 
  FileCheck2, 
  ArrowRight,
  TrendingUp,
  HelpCircle,
  MapPin,
  Sliders,
  Layers,
  Target
} from 'lucide-react';
import StatCard from '../components/StatCard';
import RiskBadge from '../components/RiskBadge';
import SeverityBadge from '../components/SeverityBadge';
import LoadingState from '../components/LoadingState';
import ErrorState from '../components/ErrorState';
import WorkIdBadge from '../components/WorkIdBadge';
import IndiaHeatmap from '../components/IndiaHeatmap';
import PolicySimulator from '../components/PolicySimulator';
import CollusionGraph from '../components/CollusionGraph';
import LiveScanner from '../components/LiveScanner';
import { Network, Cpu } from 'lucide-react';
import { getOverviewSummary, getAlertTypeSummaries, getStateSummaries } from '../api/summaries';
import { getTopPriority } from '../api/priority';
import { formatReviewPriority } from '../utils/formatters';

const TIER_COLORS = {
  'Critical Review': '#dc2626',
  'High Review': '#ea580c',
  'Medium Review': '#d97706',
  'Low Review': '#16a34a',
  'Standard': '#059669',
  'Insufficient Evidence': '#64748b',
};

export default function Dashboard({ onNavigateWork, onNavigateAlert, onNavigateTab }) {
  const [activeView, setActiveView] = useState('overview'); // 'overview', 'heatmap', 'simulator'
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [overview, setOverview] = useState(null);
  const [alertTypes, setAlertTypes] = useState([]);
  const [topStates, setTopStates] = useState([]);
  const [priorityWorks, setPriorityWorks] = useState([]);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [overviewData, typesData, statesData, priorityData] = await Promise.all([
        getOverviewSummary(),
        getAlertTypeSummaries(),
        getStateSummaries(),
        getTopPriority(5),
      ]);

      setOverview(overviewData);
      setAlertTypes(typesData || []);
      setTopStates((statesData || []).slice(0, 8)); // Top 8 states
      setPriorityWorks(Array.isArray(priorityData) ? priorityData : priorityData?.items || []);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  if (loading) return <LoadingState message="Connecting to MPLADS AI Decision Engine & loading overview statistics..." />;
  if (error) return <ErrorState message={error.message} onRetry={loadData} />;
  if (!overview) return null;

  // Prepare Risk Tier Chart Data
  const riskTierData = [
    { name: 'Critical Review', value: overview.critical_works, color: TIER_COLORS['Critical Review'] },
    { name: 'High Review', value: overview.high_works, color: TIER_COLORS['High Review'] },
    { name: 'Medium Review', value: overview.medium_works, color: TIER_COLORS['Medium Review'] },
    { name: 'Low Review', value: overview.low_works, color: TIER_COLORS['Low Review'] },
    { name: 'Standard', value: overview.standard_works, color: TIER_COLORS['Standard'] },
    { name: 'Insufficient Evidence', value: overview.insufficient_evidence_works, color: TIER_COLORS['Insufficient Evidence'] },
  ].filter(d => d.value > 0);

  // Prepare Top Alert Types Chart Data
  const topAlertTypesData = alertTypes.slice(0, 6).map(t => ({
    name: t.alert_type.replace(/_/g, ' '),
    count: t.alert_count,
    severity: t.alert_severity,
  }));

  // Prepare State Overview Data
  const stateChartData = topStates.map(s => ({
    state: s.state.length > 14 ? `${s.state.substring(0, 12)}...` : s.state,
    alerts: s.total_alerts,
    critical: s.critical_alerts,
    high: s.high_alerts,
  }));

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <Building2 size={26} color="var(--primary-700)" />
          Executive Monitoring &amp; Risk Intelligence
        </h1>
        <p className="page-description">
          National operational surveillance of Member of Parliament Local Area Development Scheme (MPLADS) implementations.
        </p>
      </div>

      {/* Interactive Feature View Toggles */}
      <div className="view-mode-tabs" style={{ display: 'flex', gap: '8px', marginBottom: '22px', flexWrap: 'wrap' }}>
        <button
          type="button"
          className={`btn ${activeView === 'overview' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveView('overview')}
          style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.84rem', padding: '7px 13px' }}
        >
          <Layers size={14} />
          Macro Surveillance
        </button>

        <button
          type="button"
          className={`btn ${activeView === 'heatmap' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveView('heatmap')}
          style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.84rem', padding: '7px 13px' }}
        >
          <MapPin size={14} />
          Geospatial Risk Heatmap
        </button>

        <button
          type="button"
          className={`btn ${activeView === 'nexus' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveView('nexus')}
          style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.84rem', padding: '7px 13px' }}
        >
          <Network size={14} />
          Contractor Collusion Nexus
        </button>

        <button
          type="button"
          className={`btn ${activeView === 'scanner' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveView('scanner')}
          style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.84rem', padding: '7px 13px' }}
        >
          <Cpu size={14} />
          Live AI Pipeline Scanner
        </button>

        <button
          type="button"
          className={`btn ${activeView === 'simulator' ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => setActiveView('simulator')}
          style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.84rem', padding: '7px 13px' }}
        >
          <Sliders size={14} />
          Policy Sandbox
        </button>
      </div>

      {/* Conditional Active View Render */}
      {activeView === 'heatmap' && (
        <IndiaHeatmap onNavigateWork={onNavigateWork} />
      )}

      {activeView === 'nexus' && (
        <CollusionGraph onNavigateWork={onNavigateWork} />
      )}

      {activeView === 'scanner' && (
        <LiveScanner onNavigateWork={onNavigateWork} />
      )}

      {activeView === 'simulator' && (
        <PolicySimulator />
      )}

      {/* KPI Stat Cards Grid */}
      <div className="stat-grid">
        <StatCard
          label="Total Monitored Works"
          value={overview.total_works?.toLocaleString()}
          subtext="Across Lok &amp; Rajya Sabha"
          icon={Building2}
        />
        <StatCard
          label="Total Review Alerts"
          value={overview.total_alerts?.toLocaleString()}
          subtext={`${overview.multi_signal_alerts?.toLocaleString()} Compound Multi-Signal`}
          icon={BellRing}
          tone="medium"
        />
        <StatCard
          label="Critical Review Works"
          value={overview.critical_works?.toLocaleString()}
          subtext="Urgent administrative review"
          icon={ShieldAlert}
          tone="critical"
        />
        <StatCard
          label="High Review Works"
          value={overview.high_works?.toLocaleString()}
          subtext="Elevated anomaly score"
          icon={AlertTriangle}
          tone="high"
        />
        <StatCard
          label="Priority Triage Queue"
          value={overview.priority_queue_size?.toLocaleString()}
          subtext="Top ranked works pool"
          icon={TrendingUp}
          tone="critical"
        />
        <StatCard
          label="Insufficient Evidence"
          value={overview.insufficient_evidence_works?.toLocaleString()}
          subtext="Data gaps requiring verification"
          icon={HelpCircle}
        />
      </div>

      {/* Charts Grid */}
      <div className="grid-2" style={{ marginBottom: '24px' }}>
        {/* Risk Tier Distribution */}
        <div className="card">
          <div className="card-title">
            <span>Portfolio Risk Tier Distribution</span>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-light)', fontWeight: 'normal' }}>
              N = {overview.total_works?.toLocaleString()} Works
            </span>
          </div>
          <div style={{ height: '260px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={riskTierData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={95}
                  paddingAngle={2}
                  dataKey="value"
                  label={({ name, percent }) => `${(percent * 100).toFixed(0)}%`}
                >
                  {riskTierData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  formatter={(val, name) => [`${Number(val).toLocaleString()} works`, name]}
                  contentStyle={{ backgroundColor: '#ffffff', borderRadius: '8px', border: '1px solid #e2e8f0' }}
                />
                <Legend verticalAlign="bottom" height={36} iconSize={10} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Top States by Alert Volume */}
        <div className="card">
          <div className="card-title">
            <span>Top States by Alert Volume</span>
            <button 
              className="btn btn-secondary btn-sm"
              onClick={() => onNavigateTab && onNavigateTab('geography')}
            >
              All States <ArrowRight size={13} />
            </button>
          </div>
          <div style={{ height: '260px' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stateChartData} margin={{ top: 10, right: 10, left: -10, bottom: 25 }}>
                <XAxis dataKey="state" angle={-25} textAnchor="end" interval={0} tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#ffffff', borderRadius: '8px', border: '1px solid #ddd6fe', boxShadow: '0 4px 12px rgba(79, 70, 229, 0.08)' }}
                />
                <Legend verticalAlign="top" height={30} iconSize={10} />
                <Bar dataKey="critical" name="Critical Alerts" fill="#dc2626" stackId="a" />
                <Bar dataKey="high" name="High Alerts" fill="#ea580c" stackId="a" />
                <Bar dataKey="alerts" name="Total Alerts" fill="#6366f1" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Highest-Priority Projects Spotlight Card */}
      <div className="card" style={{ marginBottom: '24px', background: 'linear-gradient(180deg, #ffffff 0%, #faf8ff 100%)', border: '1px solid #e0dcfc' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px', marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div style={{
              width: '38px',
              height: '38px',
              borderRadius: '10px',
              background: 'linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 4px 12px rgba(79, 70, 229, 0.25)',
              flexShrink: 0
            }}>
              <Target size={20} color="#ffffff" />
            </div>
            <div>
              <h3 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 700, color: '#1e1b4b' }}>
                Highest-Priority Projects
              </h3>
              <p style={{ margin: 0, fontSize: '0.82rem', color: '#64748b' }}>
                Dedicated operational triage queue of {overview?.priority_queue_size?.toLocaleString() || '500'} high-risk works requiring prioritized administrative audit.
              </p>
            </div>
          </div>

          <button 
            type="button"
            className="btn btn-primary btn-sm"
            onClick={() => onNavigateTab && onNavigateTab('priority-projects')}
            style={{ padding: '8px 16px', fontSize: '0.84rem', fontWeight: 600, display: 'inline-flex', alignItems: 'center', gap: '6px' }}
          >
            <span>Open Highest-Priority Projects ({overview?.priority_queue_size?.toLocaleString() || '500'})</span>
            <ArrowRight size={14} />
          </button>
        </div>

        {/* Top 3 Quick Snapshot with Decluttered Styling */}
        <div className="table-container" style={{ border: '1px solid #ede9fe' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th style={{ width: '60px', textAlign: 'center' }}>Rank</th>
                <th style={{ minWidth: '140px' }}>Work ID</th>
                <th style={{ minWidth: '220px' }}>Work Description</th>
                <th style={{ minWidth: '150px' }}>Location</th>
                <th style={{ width: '120px' }}>Risk Score</th>
                <th style={{ width: '140px' }}>Urgency</th>
                <th style={{ width: '90px', textAlign: 'right' }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {(Array.isArray(priorityWorks) ? priorityWorks : []).slice(0, 3).map((item, idx) => {
                if (!item) return null;
                const priorityInfo = formatReviewPriority(item.review_priority);
                return (
                  <tr key={item.work_id || idx}>
                    <td className="font-mono" style={{ textAlign: 'center', fontWeight: 700, color: 'var(--primary-700)', fontSize: '0.85rem' }}>
                      #{item.priority_rank || idx + 1}
                    </td>
                    <td>
                      <WorkIdBadge workId={item.work_id} onClick={onNavigateWork} size="sm" />
                    </td>
                    <td style={{ maxWidth: '280px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      <span title={item.work_title || 'MPLADS Development Project'}>
                        {item.work_title || 'MPLADS Development Project'}
                      </span>
                    </td>
                    <td style={{ whiteSpace: 'nowrap', fontSize: '0.82rem' }}>
                      <span style={{ fontWeight: 600, color: '#334155' }}>{item.district}</span>, {item.state}
                    </td>
                    <td className="font-mono">
                      <span style={{ whiteSpace: 'nowrap', fontWeight: 700, color: '#1e1b4b' }}>
                        {Number(item.risk_score).toFixed(1)}{' '}
                        <span style={{ fontSize: '0.74rem', color: '#64748b', fontWeight: 500 }}>/ 100</span>
                      </span>
                    </td>
                    <td>
                      <span className={`badge-urgency ${priorityInfo.tier}`}>
                        {priorityInfo.label}
                      </span>
                    </td>
                    <td style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                      <button
                        type="button"
                        className="btn btn-secondary btn-sm"
                        onClick={() => onNavigateWork && onNavigateWork(item.work_id)}
                        style={{ padding: '3px 10px', fontSize: '0.75rem' }}
                      >
                        Dossier
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
