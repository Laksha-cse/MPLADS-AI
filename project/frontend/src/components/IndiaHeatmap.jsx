import React, { useState, useEffect } from 'react';
import { MapPin, AlertTriangle, ShieldAlert, ArrowRight, RefreshCw } from 'lucide-react';
import { getStateSummaries, getDistrictSummaries } from '../api/summaries';
import { formatCurrency } from '../utils/formatters';

// Geographic centroid and SVG layout mapping for Indian States/UTs
const STATE_COORDINATES = {
  'Jammu and Kashmir': { x: 140, y: 55, code: 'JK' },
  'Himachal Pradesh': { x: 165, y: 95, code: 'HP' },
  'Punjab': { x: 135, y: 115, code: 'PB' },
  'Uttarakhand': { x: 195, y: 115, code: 'UK' },
  'Haryana': { x: 155, y: 140, code: 'HR' },
  'Delhi': { x: 170, y: 145, code: 'DL' },
  'Rajasthan': { x: 110, y: 180, code: 'RJ' },
  'Uttar Pradesh': { x: 220, y: 175, code: 'UP' },
  'Bihar': { x: 300, y: 195, code: 'BR' },
  'Sikkim': { x: 345, y: 165, code: 'SK' },
  'West Bengal': { x: 330, y: 240, code: 'WB' },
  'Assam': { x: 400, y: 185, code: 'AS' },
  'Arunachal Pradesh': { x: 435, y: 155, code: 'AR' },
  'Nagaland': { x: 440, y: 195, code: 'NL' },
  'Manipur': { x: 435, y: 220, code: 'MN' },
  'Mizoram': { x: 420, y: 245, code: 'MZ' },
  'Tripura': { x: 395, y: 240, code: 'TR' },
  'Meghalaya': { x: 385, y: 205, code: 'ML' },
  'Jharkhand': { x: 285, y: 235, code: 'JH' },
  'Odisha': { x: 280, y: 285, code: 'OD' },
  'Chhattisgarh': { x: 235, y: 255, code: 'CG' },
  'Madhya Pradesh': { x: 180, y: 230, code: 'MP' },
  'Gujarat': { x: 75, y: 235, code: 'GJ' },
  'Maharashtra': { x: 140, y: 310, code: 'MH' },
  'Telangana': { x: 195, y: 345, code: 'TS' },
  'Andhra Pradesh': { x: 200, y: 405, code: 'AP' },
  'Karnataka': { x: 135, y: 410, code: 'KA' },
  'Goa': { x: 105, y: 395, code: 'GA' },
  'Kerala': { x: 140, y: 490, code: 'KL' },
  'Tamil Nadu': { x: 180, y: 480, code: 'TN' },
};

export default function IndiaHeatmap({ onSelectState = null, onNavigateWork = null }) {
  const [states, setStates] = useState([]);
  const [districts, setDistricts] = useState([]);
  const [selectedState, setSelectedState] = useState(null);
  const [hoveredState, setHoveredState] = useState(null);
  const [loading, setLoading] = useState(true);
  const [districtsLoading, setDistrictsLoading] = useState(false);

  useEffect(() => {
    let mounted = true;
    getStateSummaries()
      .then((data) => {
        if (mounted) {
          setStates(data || []);
          setLoading(false);
        }
      })
      .catch(() => {
        if (mounted) setLoading(false);
      });
    return () => { mounted = false; };
  }, []);

  useEffect(() => {
    if (!selectedState) {
      setDistricts([]);
      return;
    }
    let mounted = true;
    setDistrictsLoading(true);
    getDistrictSummaries({ state: selectedState })
      .then((data) => {
        if (mounted) {
          setDistricts(data || []);
          setDistrictsLoading(false);
        }
      })
      .catch(() => {
        if (mounted) setDistrictsLoading(false);
      });
    return () => { mounted = false; };
  }, [selectedState]);

  // Lookup state data by name
  const stateMap = {};
  states.forEach((s) => {
    stateMap[s.state] = s;
  });

  const activeHover = hoveredState ? stateMap[hoveredState] : null;
  const activeSelected = selectedState ? stateMap[selectedState] : null;

  const handleStateClick = (stateName) => {
    const next = selectedState === stateName ? null : stateName;
    setSelectedState(next);
    if (onSelectState) onSelectState(next);
  };

  const getRiskColor = (item) => {
    if (!item) return '#ede9fe';
    if (item.critical_alerts > 10 || item.high_alerts > 400) return '#ef4444'; // Red (Preserved)
    if (item.high_alerts > 150) return '#f97316'; // Amber / Orange (Preserved)
    if (item.total_alerts > 100) return '#eab308'; // Yellow (Preserved)
    if (item.total_alerts > 0) return '#6366f1'; // Indigo for standard alerts
    return '#10b981'; // Green (Preserved)
  };

  return (
    <div className="card heatmap-card" style={{ marginBottom: '1.5rem' }}>
      <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2 style={{ fontSize: '1.15rem', display: 'flex', alignItems: 'center', gap: '8px', color: '#1e1b4b' }}>
            <MapPin size={18} color="#4f46e5" />
            Interactive Geospatial Risk Surveillance
          </h2>
          <p style={{ color: '#4338ca', fontSize: '0.82rem', marginTop: '2px', fontWeight: 500 }}>
            Click any state to drill down into district-level alert concentrations and high-risk clusters.
          </p>
        </div>

        {selectedState && (
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => handleStateClick(null)}
            style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
          >
            <RefreshCw size={13} />
            Reset State Filter
          </button>
        )}
      </div>

      <div className="card-body" style={{ padding: '1rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: selectedState ? '1.1fr 1fr' : '1.3fr 0.9fr', gap: '1.5rem', alignItems: 'start' }}>
          
          {/* Interactive SVG Heatmap */}
          <div className="map-viewport" style={{ position: 'relative', background: '#faf8ff', borderRadius: '10px', padding: '12px', border: '1px solid #ddd6fe' }}>
            <svg
              viewBox="0 0 500 550"
              style={{ width: '100%', height: 'auto', maxHeight: '440px', filter: 'drop-shadow(0 2px 8px rgba(79,70,229,0.06))' }}
              role="img"
              aria-label="Map of Indian States Risk Concentration"
            >
              {/* Regional base decorative contours */}
              <circle cx="230" cy="280" r="210" fill="#f3effe" opacity="0.6" />

              {/* Render State Nodes / Hotspots */}
              {Object.entries(STATE_COORDINATES).map(([stateName, coord]) => {
                const data = stateMap[stateName];
                const isSelected = selectedState === stateName;
                const isHovered = hoveredState === stateName;
                const fillColor = getRiskColor(data);
                const alertCount = data ? data.total_alerts : 0;
                const radius = isSelected ? 19 : isHovered ? 17 : Math.min(16, Math.max(9, Math.sqrt(alertCount) * 0.45 + 8));

                return (
                  <g
                    key={stateName}
                    style={{ cursor: 'pointer', transition: 'transform 0.15s ease' }}
                    onClick={() => handleStateClick(stateName)}
                    onMouseEnter={() => setHoveredState(stateName)}
                    onMouseLeave={() => setHoveredState(null)}
                  >
                    {/* Pulsing ring for critical states */}
                    {data && data.critical_alerts > 5 && (
                      <circle
                        cx={coord.x}
                        cy={coord.y}
                        r={radius + 5}
                        fill="none"
                        stroke="#ef4444"
                        strokeWidth="1.5"
                        strokeDasharray="3 3"
                        opacity="0.8"
                      />
                    )}

                    {/* Main state hotspot */}
                    <circle
                      cx={coord.x}
                      cy={coord.y}
                      r={radius}
                      fill={fillColor}
                      stroke={isSelected ? '#0f172a' : '#ffffff'}
                      strokeWidth={isSelected ? '2.5' : '1.5'}
                      opacity={isSelected || isHovered ? 1 : 0.88}
                    />

                    {/* State abbreviation code */}
                    <text
                      x={coord.x}
                      y={coord.y + 3.5}
                      textAnchor="middle"
                      fill="#ffffff"
                      fontSize={radius > 12 ? '9px' : '7.5px'}
                      fontWeight="bold"
                      style={{ pointerEvents: 'none', userSelect: 'none' }}
                    >
                      {coord.code}
                    </text>
                  </g>
                );
              })}
            </svg>

            {/* Map Legend */}
            <div style={{ display: 'flex', gap: '12px', justifyContent: 'center', marginTop: '8px', fontSize: '0.74rem', color: 'var(--text-muted)' }}>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#ef4444' }} /> Critical / High
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#f97316' }} /> Elevated
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#6366f1' }} /> Standard
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                <span style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#10b981' }} /> Low Risk
              </span>
            </div>
          </div>

          {/* Side Info & District Drill-down Panel */}
          <div className="state-detail-panel">
            {selectedState && activeSelected ? (
              <div style={{ animation: 'fadeIn 0.2s ease-in-out' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', borderBottom: '1px solid var(--border-color)', paddingBottom: '8px', marginBottom: '12px' }}>
                  <div>
                    <span style={{ fontSize: '0.74rem', textTransform: 'uppercase', color: 'var(--primary)', fontWeight: 700 }}>
                      Selected Territory
                    </span>
                    <h3 style={{ fontSize: '1.25rem', margin: 0, color: 'var(--text-main)' }}>
                      {selectedState}
                    </h3>
                  </div>
                  <span className="badge badge-critical" style={{ fontSize: '0.8rem' }}>
                    {activeSelected.critical_alerts} Critical Alerts
                  </span>
                </div>

                {/* State Mini KPI Grid */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '8px', marginBottom: '14px' }}>
                  <div style={{ background: '#f8fafc', padding: '8px', borderRadius: '6px', textAlign: 'center' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Total Works</div>
                    <div style={{ fontSize: '1.1rem', fontWeight: 'bold' }}>{activeSelected.total_scored_works?.toLocaleString()}</div>
                  </div>
                  <div style={{ background: '#fef2f2', padding: '8px', borderRadius: '6px', textAlign: 'center' }}>
                    <div style={{ fontSize: '0.7rem', color: '#b91c1c' }}>Total Alerts</div>
                    <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#b91c1c' }}>{activeSelected.total_alerts?.toLocaleString()}</div>
                  </div>
                  <div style={{ background: '#f8fafc', padding: '8px', borderRadius: '6px', textAlign: 'center' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Avg Risk Score</div>
                    <div style={{ fontSize: '1.1rem', fontWeight: 'bold' }}>{Number(activeSelected.mean_risk_score || 0).toFixed(1)}</div>
                  </div>
                </div>

                {/* District Drill-down List */}
                <h4 style={{ fontSize: '0.88rem', fontWeight: 600, marginBottom: '8px', color: 'var(--text-main)' }}>
                  Top Flagged Districts in {selectedState} ({districts.length})
                </h4>

                {districtsLoading ? (
                  <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.82rem' }}>
                    Loading district surveillance data...
                  </div>
                ) : districts.length === 0 ? (
                  <div style={{ padding: '1rem', background: '#f8fafc', borderRadius: '6px', textAlign: 'center', fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                    No flagged district concentrations found.
                  </div>
                ) : (
                  <div style={{ maxHeight: '250px', overflowY: 'auto', border: '1px solid var(--border-color)', borderRadius: '6px' }}>
                    <table className="table" style={{ fontSize: '0.78rem' }}>
                      <thead style={{ position: 'sticky', top: 0, background: '#f8fafc' }}>
                        <tr>
                          <th>District</th>
                          <th>Works</th>
                          <th>Alerts</th>
                          <th>Risk</th>
                        </tr>
                      </thead>
                      <tbody>
                        {districts.slice(0, 15).map((d) => (
                          <tr key={d.district}>
                            <td style={{ fontWeight: 600 }}>{d.district}</td>
                            <td>{d.total_scored_works}</td>
                            <td>
                              <span style={{ color: d.critical_alerts > 0 ? '#b91c1c' : d.high_alerts > 0 ? '#c2410c' : 'inherit', fontWeight: d.critical_alerts > 0 ? 700 : 500 }}>
                                {d.total_alerts}
                              </span>
                            </td>
                            <td>
                              <span className={`badge ${d.critical_alerts > 0 ? 'badge-critical' : d.high_alerts > 0 ? 'badge-high' : 'badge-neutral'}`} style={{ fontSize: '0.7rem' }}>
                                {Number(d.mean_risk_score || 0).toFixed(1)}
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            ) : (
              /* Default State Summary Ranking */
              <div>
                <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '6px', color: 'var(--text-main)' }}>
                  State Alert Priority Ranking
                </h3>
                <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '10px' }}>
                  Hover over or click any state on the map to filter. Highest review volumes shown below:
                </p>

                <div style={{ maxHeight: '340px', overflowY: 'auto', border: '1px solid var(--border-color)', borderRadius: '6px' }}>
                  <table className="table" style={{ fontSize: '0.78rem' }}>
                    <thead style={{ position: 'sticky', top: 0, background: '#f8fafc' }}>
                      <tr>
                        <th>State / UT</th>
                        <th>Works</th>
                        <th>Alerts</th>
                        <th>Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      {states.slice(0, 10).map((st) => (
                        <tr
                          key={st.state}
                          style={{ cursor: 'pointer', background: hoveredState === st.state ? '#f1f5f9' : 'transparent' }}
                          onClick={() => handleStateClick(st.state)}
                        >
                          <td style={{ fontWeight: 600 }}>{st.state}</td>
                          <td>{st.total_scored_works?.toLocaleString()}</td>
                          <td>
                            <span style={{ fontWeight: 700, color: st.critical_alerts > 5 ? '#b91c1c' : '#c2410c' }}>
                              {st.total_alerts?.toLocaleString()}
                            </span>
                          </td>
                          <td>
                            <button
                              type="button"
                              className="btn btn-secondary btn-sm"
                              style={{ padding: '2px 6px', fontSize: '0.7rem' }}
                              onClick={(e) => {
                                e.stopPropagation();
                                handleStateClick(st.state);
                              }}
                            >
                              Explore <ArrowRight size={10} style={{ marginLeft: '3px' }} />
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>

        </div>
      </div>
    </div>
  );
}
