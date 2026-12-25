import React, { useState, useEffect } from 'react';
import { 
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend 
} from 'recharts';
import { MapPin, Building, ShieldAlert, ArrowRight, RefreshCw } from 'lucide-react';
import LoadingState from '../components/LoadingState';
import ErrorState from '../components/ErrorState';
import { getStateSummaries, getDistrictSummaries } from '../api/summaries';

export default function GeographicAnalysis({ onSelectStateWorks }) {
  const [states, setStates] = useState([]);
  const [selectedState, setSelectedState] = useState('');
  const [districts, setDistricts] = useState([]);
  const [loadingStates, setLoadingStates] = useState(true);
  const [loadingDistricts, setLoadingDistricts] = useState(false);
  const [error, setError] = useState(null);

  // Load all 32 States on mount
  useEffect(() => {
    setLoadingStates(true);
    getStateSummaries()
      .then((data) => {
        setStates(data || []);
        if (data && data.length > 0) {
          setSelectedState(data[0].state);
        }
      })
      .catch((err) => {
        console.error('Failed to load state summaries:', err);
        setError(err);
      })
      .finally(() => setLoadingStates(false));
  }, []);

  // Load districts when selectedState changes
  useEffect(() => {
    if (!selectedState) return;

    setLoadingDistricts(true);
    getDistrictSummaries(selectedState)
      .then((data) => {
        setDistricts(data || []);
      })
      .catch((err) => {
        console.error('Failed to load district summaries:', err);
      })
      .finally(() => setLoadingDistricts(false));
  }, [selectedState]);

  if (loadingStates) return <LoadingState message="Aggregating geographic risk distribution across 32 States &amp; UTs..." />;
  if (error) return <ErrorState message={error.message} />;

  // Top 10 States Chart Data
  const chartStates = states.slice(0, 10).map((s) => ({
    name: s.state.length > 15 ? `${s.state.substring(0, 13)}...` : s.state,
    critical: s.critical_alerts,
    high: s.high_alerts,
    medium: s.medium_alerts,
    total: s.total_alerts,
  }));

  return (
    <div>
      <div className="page-header">
        <h1 className="page-title">
          <MapPin size={26} color="var(--primary-700)" />
          Geographic Risk Distribution &amp; State Aggregations
        </h1>
        <p className="page-description">
          Cross-jurisdictional analytics covering 32 States/UTs and 576 Administrative Districts across India.
        </p>
      </div>

      {/* Top States Comparison Chart */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <div className="card-title">
          <span>Top 10 States / Union Territories by Alert Volume</span>
          <span style={{ fontSize: '0.78rem', color: 'var(--text-light)', fontWeight: 'normal' }}>
            Census: 32 States Represented
          </span>
        </div>
        <div style={{ height: '300px' }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartStates} margin={{ top: 10, right: 20, left: 0, bottom: 35 }}>
              <XAxis dataKey="name" angle={-30} textAnchor="end" interval={0} tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip 
                contentStyle={{ backgroundColor: '#ffffff', borderRadius: '8px', border: '1px solid #e2e8f0' }}
              />
              <Legend verticalAlign="top" height={36} iconSize={10} />
              <Bar dataKey="critical" name="Critical Alerts" fill="#dc2626" stackId="a" />
              <Bar dataKey="high" name="High Alerts" fill="#ea580c" stackId="a" />
              <Bar dataKey="medium" name="Medium Alerts" fill="#d97706" stackId="a" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* State Selector & District Drill-down */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '14px', marginBottom: '16px' }}>
          <div>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--primary-900)' }}>
              District-Level Breakdown for Selected State
            </h3>
            <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
              Select any State/UT to analyze localized district monitoring metrics.
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <label style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-muted)' }}>State:</label>
            <select
              className="filter-select"
              value={selectedState}
              onChange={(e) => setSelectedState(e.target.value)}
              style={{ minWidth: '220px', fontWeight: 600 }}
            >
              {states.map((st) => (
                <option key={st.state} value={st.state}>
                  {st.state} ({(st.total_alerts ?? 0).toLocaleString()} alerts)
                </option>
              ))}
            </select>
          </div>
        </div>

        {loadingDistricts ? (
          <LoadingState message={`Loading districts for ${selectedState}...`} />
        ) : districts.length === 0 ? (
          <div style={{ padding: '24px', textAlign: 'center', color: 'var(--text-light)', fontStyle: 'italic' }}>
            No district records registered for {selectedState}.
          </div>
        ) : (
          <div className="table-container" style={{ maxHeight: '420px', overflowY: 'auto' }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>District Name</th>
                  <th>Scored Works</th>
                  <th>Total Alerts</th>
                  <th>Critical Alerts</th>
                  <th>High Alerts</th>
                  <th>Multi-Signal Escalated</th>
                  <th>Mean Risk Score</th>
                </tr>
              </thead>
              <tbody>
                {districts.map((d) => (
                  <tr key={d.district}>
                    <td style={{ fontWeight: 600, color: 'var(--primary-900)' }}>
                      {d.district}
                    </td>
                    <td className="font-mono">{d.total_scored_works?.toLocaleString()}</td>
                    <td className="font-mono" style={{ fontWeight: 600 }}>
                      {d.total_alerts?.toLocaleString()}
                    </td>
                    <td>
                      {d.critical_alerts > 0 ? (
                        <span className="badge badge-critical font-mono">{d.critical_alerts}</span>
                      ) : (
                        <span style={{ color: 'var(--text-light)' }}>0</span>
                      )}
                    </td>
                    <td>
                      {d.high_alerts > 0 ? (
                        <span className="badge badge-high font-mono">{d.high_alerts}</span>
                      ) : (
                        <span style={{ color: 'var(--text-light)' }}>0</span>
                      )}
                    </td>
                    <td>
                      {d.multi_signal_alerts > 0 ? (
                        <span className="badge badge-medium font-mono">{d.multi_signal_alerts}</span>
                      ) : (
                        <span style={{ color: 'var(--text-light)' }}>0</span>
                      )}
                    </td>
                    <td className="font-mono" style={{ fontWeight: 600 }}>
                      {Number(d.mean_risk_score).toFixed(1)} / 100
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Complete States Master Table */}
      <div className="card">
        <div className="card-title">
          <span>National State Census (All 32 States &amp; UTs)</span>
        </div>
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>State / Union Territory</th>
                <th>Total Works</th>
                <th>Total Alerts</th>
                <th>Critical</th>
                <th>High</th>
                <th>Multi-Signal</th>
                <th>Mean Score</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {states.map((s) => (
                <tr key={s.state}>
                  <td style={{ fontWeight: 600, color: 'var(--primary-900)' }}>
                    {s.state}
                  </td>
                  <td className="font-mono">{s.total_scored_works?.toLocaleString()}</td>
                  <td className="font-mono" style={{ fontWeight: 600 }}>{s.total_alerts?.toLocaleString()}</td>
                  <td>
                    {s.critical_alerts > 0 ? (
                      <span className="badge badge-critical font-mono">{s.critical_alerts}</span>
                    ) : '0'}
                  </td>
                  <td>
                    {s.high_alerts > 0 ? (
                      <span className="badge badge-high font-mono">{s.high_alerts}</span>
                    ) : '0'}
                  </td>
                  <td className="font-mono">{s.multi_signal_alerts}</td>
                  <td className="font-mono" style={{ fontWeight: 600 }}>{Number(s.mean_risk_score).toFixed(1)}</td>
                  <td>
                    <button
                      className="btn btn-secondary btn-sm"
                      onClick={() => setSelectedState(s.state)}
                    >
                      View Districts
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
