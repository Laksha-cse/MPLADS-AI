import React, { useState } from 'react';
import { Network, ShieldAlert, AlertTriangle, Eye, ArrowRight, Filter, Info, CheckCircle2 } from 'lucide-react';
import { formatCurrency } from '../utils/formatters';

// Network nodes: Contractors, Districts, and Project Works
const NETWORK_DATA = {
  contractors: [
    { id: 'V1', name: 'SK ENTERPRISES', worksCount: 14, totalFunds: 48600000, risk: 'CRITICAL', mainDistrict: 'Hamirpur', sharePct: 84.2, flag: 'Extreme Single-Vendor Monopoly' },
    { id: 'V2', name: 'SHREE BALAJI INFRATECH', worksCount: 22, totalFunds: 72400000, risk: 'HIGH', mainDistrict: 'Budaun', sharePct: 76.5, flag: 'Cross-District Sprawl (5 Districts)' },
    { id: 'V3', name: 'M/S GUPTA BROTHERS', worksCount: 18, totalFunds: 61200000, risk: 'CRITICAL', mainDistrict: 'Patna', sharePct: 68.9, flag: 'March Rush Tender Batching' },
    { id: 'V4', name: 'ROYAL CONSTRUCTIONS', worksCount: 9, totalFunds: 31000000, risk: 'MEDIUM', mainDistrict: 'Varanasi', sharePct: 42.1, flag: 'Sub-Ceiling Tender Clustering' },
    { id: 'V5', name: 'GRAM PANCHAYAT NODAL', worksCount: 45, totalFunds: 125000000, risk: 'STANDARD', mainDistrict: 'Siddharthnagar', sharePct: 22.0, flag: 'Decentralized Civic Execution' },
  ],
  districts: [
    { id: 'D1', name: 'Hamirpur (UP)', x: 180, y: 150, contractorId: 'V1' },
    { id: 'D2', name: 'Budaun (UP)', x: 380, y: 130, contractorId: 'V2' },
    { id: 'D3', name: 'Patna (Bihar)', x: 580, y: 180, contractorId: 'V3' },
    { id: 'D4', name: 'Varanasi (UP)', x: 260, y: 320, contractorId: 'V4' },
    { id: 'D5', name: 'Siddharthnagar (UP)', x: 480, y: 340, contractorId: 'V5' },
  ],
  works: [
    // Connected to V1 / D1
    { id: 'WS/MP847/2025-2026/91485', shortId: 'WRK-91485', title: 'Lighting of Public Spaces', amount: 443787, contractorId: 'V1', districtId: 'D1', x: 100, y: 100, tier: 'CRITICAL' },
    { id: 'WS/MP847/2025-2026/91486', shortId: 'WRK-91486', title: 'Semi Mast Light Block B', amount: 443787, contractorId: 'V1', districtId: 'D1', x: 110, y: 210, tier: 'CRITICAL' },
    { id: 'WS/MP847/2025-2026/91490', shortId: 'WRK-91490', title: 'Solar Street Pole Install', amount: 495000, contractorId: 'V1', districtId: 'D1', x: 220, y: 80, tier: 'HIGH' },
    
    // Connected to V2 / D2
    { id: 'WS/MP620/2024-2025/89240', shortId: 'WRK-89240', title: 'Road & Drainage Phase 1', amount: 2450000, contractorId: 'V2', districtId: 'D2', x: 360, y: 50, tier: 'CRITICAL' },
    { id: 'WS/MP620/2024-2025/89241', shortId: 'WRK-89241', title: 'Road & Drainage Phase 2', amount: 2450000, contractorId: 'V2', districtId: 'D2', x: 460, y: 90, tier: 'HIGH' },
    { id: 'WS/MP620/2024-2025/89245', shortId: 'WRK-89245', title: 'Interlocking Road Village C', amount: 1980000, contractorId: 'V2', districtId: 'D2', x: 320, y: 220, tier: 'HIGH' },
    
    // Connected to V3 / D3
    { id: 'WS/MP412/2024-2025/74102', shortId: 'WRK-74102', title: 'Community Hall Construction', amount: 4850000, contractorId: 'V3', districtId: 'D3', x: 640, y: 110, tier: 'CRITICAL' },
    { id: 'WS/MP412/2024-2025/74105', shortId: 'WRK-74105', title: 'Community Hall Boundary Wall', amount: 980000, contractorId: 'V3', districtId: 'D3', x: 670, y: 220, tier: 'HIGH' },
    { id: 'WS/MP412/2024-2025/74110', shortId: 'WRK-74110', title: 'Hall Interior & Sanitation', amount: 995000, contractorId: 'V3', districtId: 'D3', x: 570, y: 270, tier: 'HIGH' },
    
    // Connected to V4 / D4
    { id: 'WS/MP105/2023-2024/51204', shortId: 'WRK-51204', title: 'Water Tanker Shed', amount: 1450000, contractorId: 'V4', districtId: 'D4', x: 200, y: 390, tier: 'HIGH' },
    { id: 'WS/MP105/2023-2024/51208', shortId: 'WRK-51208', title: 'Borewell Installation Unit', amount: 985000, contractorId: 'V4', districtId: 'D4', x: 310, y: 410, tier: 'MEDIUM' },
  ]
};

export default function CollusionGraph({ onNavigateWork = null }) {
  const [selectedContractor, setSelectedContractor] = useState(NETWORK_DATA.contractors[0]);
  const [filterMode, setFilterMode] = useState('ALL'); // 'ALL', 'CRITICAL', 'MONOPOLY'
  const [hoveredNode, setHoveredNode] = useState(null);

  const activeContractor = selectedContractor || NETWORK_DATA.contractors[0];

  // Filter contractors based on mode
  const displayedContractors = NETWORK_DATA.contractors.filter((c) => {
    if (filterMode === 'CRITICAL') return c.risk === 'CRITICAL';
    if (filterMode === 'MONOPOLY') return c.sharePct >= 70;
    return true;
  });

  return (
    <div className="card collusion-graph-card" style={{ marginBottom: '1.5rem' }}>
      <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2 style={{ fontSize: '1.15rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Network size={18} color="var(--primary)" />
            Contractor Collusion &amp; Procurement Nexus Graph
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginTop: '2px' }}>
            Interactive bipartite entity-relationship graph exposing vendor monopolies, duplicate ring bidding, and cross-district sprawl.
          </p>
        </div>

        {/* Filter Pills */}
        <div style={{ display: 'flex', gap: '6px' }}>
          <button
            type="button"
            className={`btn btn-sm ${filterMode === 'ALL' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setFilterMode('ALL')}
            style={{ fontSize: '0.75rem', padding: '4px 10px' }}
          >
            All Entities
          </button>
          <button
            type="button"
            className={`btn btn-sm ${filterMode === 'CRITICAL' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setFilterMode('CRITICAL')}
            style={{ fontSize: '0.75rem', padding: '4px 10px' }}
          >
            Critical Collusion Rings
          </button>
          <button
            type="button"
            className={`btn btn-sm ${filterMode === 'MONOPOLY' ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setFilterMode('MONOPOLY')}
            style={{ fontSize: '0.75rem', padding: '4px 10px' }}
          >
            Monopolies (&gt;70% Share)
          </button>
        </div>
      </div>

      <div className="card-body" style={{ padding: '1.25rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1.4fr 1fr', gap: '1.5rem', alignItems: 'start' }}>
          
          {/* Interactive SVG Network Graph Canvas */}
          <div className="graph-canvas-container" style={{ position: 'relative', background: '#171435', borderRadius: '10px', padding: '12px', border: '1px solid #312e81', overflow: 'hidden' }}>
            
            {/* High-tech canvas overlay tags */}
            <div style={{ position: 'absolute', top: '12px', left: '16px', zIndex: 10, display: 'flex', gap: '10px', fontSize: '0.72rem', color: '#c4b5fd' }}>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '5px' }}>
                <span style={{ width: '9px', height: '9px', borderRadius: '50%', background: '#a78bfa' }} /> District Authority
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '5px' }}>
                <span style={{ width: '9px', height: '9px', background: '#f59e0b', transform: 'rotate(45deg)' }} /> Contractor
              </span>
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: '5px' }}>
                <span style={{ width: '9px', height: '9px', borderRadius: '2px', background: '#ef4444' }} /> Flagged Project
              </span>
            </div>

            <svg
              viewBox="0 0 750 480"
              style={{ width: '100%', height: 'auto', maxHeight: '460px', display: 'block' }}
              role="img"
              aria-label="Interactive Collusion Network Graph"
            >
              {/* Grid Background Effect */}
              <defs>
                <pattern id="nexusGrid" width="30" height="30" patternUnits="userSpaceOnUse">
                  <path d="M 30 0 L 0 0 0 30" fill="none" stroke="rgba(196, 181, 253, 0.08)" strokeWidth="1" />
                </pattern>
                <linearGradient id="linkGradientRed" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#a78bfa" stopOpacity="0.8" />
                  <stop offset="100%" stopColor="#ef4444" stopOpacity="0.8" />
                </linearGradient>
                <linearGradient id="linkGradientAmber" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#a78bfa" stopOpacity="0.6" />
                  <stop offset="100%" stopColor="#f59e0b" stopOpacity="0.6" />
                </linearGradient>
              </defs>

              <rect width="750" height="480" fill="url(#nexusGrid)" />

              {/* Connecting Lines between Districts and Works */}
              {NETWORK_DATA.works.map((w) => {
                const dist = NETWORK_DATA.districts.find((d) => d.id === w.districtId);
                if (!dist) return null;
                const isSelected = activeContractor.id === w.contractorId;
                const strokeColor = isSelected ? '#f43f5e' : 'rgba(196, 181, 253, 0.18)';
                const strokeWidth = isSelected ? '2' : '1';

                return (
                  <line
                    key={`line-${w.id}`}
                    x1={dist.x}
                    y1={dist.y}
                    x2={w.x}
                    y2={w.y}
                    stroke={strokeColor}
                    strokeWidth={strokeWidth}
                    strokeDasharray={isSelected ? '4 2' : undefined}
                    opacity={isSelected ? 0.9 : 0.4}
                  />
                );
              })}

              {/* District Hub Nodes */}
              {NETWORK_DATA.districts.map((d) => {
                const isSelected = activeContractor.mainDistrict.includes(d.name.split(' ')[0]);
                return (
                  <g
                    key={d.id}
                    style={{ cursor: 'pointer' }}
                    onClick={() => {
                      const c = NETWORK_DATA.contractors.find((x) => x.id === d.contractorId);
                      if (c) setSelectedContractor(c);
                    }}
                  >
                    {isSelected && (
                      <circle cx={d.x} cy={d.y} r="28" fill="none" stroke="#a78bfa" strokeWidth="1.5" strokeDasharray="3 3" opacity="0.7" />
                    )}
                    <circle cx={d.x} cy={d.y} r="20" fill="#1e1b4b" stroke="#a78bfa" strokeWidth="2.5" />
                    <text x={d.x} y={d.y + 4} textAnchor="middle" fill="#ffffff" fontSize="9px" fontWeight="bold">
                      IDA
                    </text>
                    <text x={d.x} y={d.y + 32} textAnchor="middle" fill="#c4b5fd" fontSize="8.5px" fontWeight="600">
                      {d.name}
                    </text>
                  </g>
                );
              })}

              {/* Work Leaf Nodes */}
              {NETWORK_DATA.works.map((w) => {
                const isSelected = activeContractor.id === w.contractorId;
                const fillColor = w.tier === 'CRITICAL' ? '#ef4444' : w.tier === 'HIGH' ? '#f97316' : '#eab308';
                return (
                  <g
                    key={w.id}
                    style={{ cursor: 'pointer', transition: 'all 0.2s ease' }}
                    onClick={() => onNavigateWork && onNavigateWork(w.id)}
                    onMouseEnter={() => setHoveredNode(w)}
                    onMouseLeave={() => setHoveredNode(null)}
                  >
                    {isSelected && (
                      <circle cx={w.x} cy={w.y} r="14" fill="none" stroke={fillColor} strokeWidth="1.5" opacity="0.8" />
                    )}
                    <rect
                      x={w.x - 7}
                      y={w.y - 7}
                      width="14"
                      height="14"
                      fill={fillColor}
                      stroke="#ffffff"
                      strokeWidth="1.5"
                      rx="3"
                    />
                    <text x={w.x} y={w.y - 10} textAnchor="middle" fill="#e2e8f0" fontSize="7.5px" fontWeight="bold">
                      #{w.shortId}
                    </text>
                  </g>
                );
              })}

              {/* Tooltip on Hover */}
              {hoveredNode && (
                <g style={{ pointerEvents: 'none' }}>
                  <rect
                    x={hoveredNode.x - 70}
                    y={hoveredNode.y - 48}
                    width="140"
                    height="36"
                    fill="rgba(15, 23, 42, 0.95)"
                    stroke="#38bdf8"
                    strokeWidth="1"
                    rx="4"
                  />
                  <text x={hoveredNode.x} y={hoveredNode.y - 32} textAnchor="middle" fill="#ffffff" fontSize="8px" fontWeight="bold">
                    #{hoveredNode.shortId}: {formatCurrency(hoveredNode.amount)}
                  </text>
                  <text x={hoveredNode.x} y={hoveredNode.y - 20} textAnchor="middle" fill="#94a3b8" fontSize="7px">
                    Click to Open Full 360° Dossier
                  </text>
                </g>
              )}
            </svg>

            <div style={{ textAlign: 'center', fontSize: '0.72rem', color: '#64748b', marginTop: '6px' }}>
              💡 Click any project node (square) to inspect its full dossier, or select a contractor on the right to trace its nexus.
            </div>
          </div>

          {/* Side Entity Details & Collusion Forensic Card */}
          <div className="nexus-intel-panel">
            
            {/* Entity Selector Pills */}
            <div style={{ marginBottom: '14px' }}>
              <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', color: 'var(--text-muted)', fontWeight: 700 }}>
                Tracked Commercial Entities:
              </span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', marginTop: '6px' }}>
                {displayedContractors.map((c) => {
                  const isSelected = activeContractor.id === c.id;
                  return (
                    <div
                      key={c.id}
                      onClick={() => setSelectedContractor(c)}
                      style={{
                        padding: '8px 12px',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        border: isSelected ? '1.5px solid var(--primary)' : '1px solid var(--border-color)',
                        background: isSelected ? 'rgba(37, 99, 235, 0.06)' : '#ffffff',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        transition: 'all 0.15s ease'
                      }}
                    >
                      <div>
                        <div style={{ fontWeight: 600, fontSize: '0.84rem', color: isSelected ? 'var(--primary)' : 'var(--text-main)' }}>
                          {c.name}
                        </div>
                        <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                          Primary Base: {c.mainDistrict} • {c.worksCount} Works
                        </div>
                      </div>
                      <span className={`badge ${c.risk === 'CRITICAL' ? 'badge-critical' : c.risk === 'HIGH' ? 'badge-high' : 'badge-neutral'}`} style={{ fontSize: '0.7rem' }}>
                        {c.sharePct}% Share
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Selected Contractor Deep Forensic Card */}
            {activeContractor && (
              <div style={{ background: '#f8fafc', padding: '14px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '8px' }}>
                  <div>
                    <span style={{ fontSize: '0.7rem', color: 'var(--primary)', fontWeight: 700, textTransform: 'uppercase' }}>
                      Selected Commercial Nexus
                    </span>
                    <h3 style={{ fontSize: '1.05rem', margin: '2px 0 0 0', color: 'var(--text-main)' }}>
                      {activeContractor.name}
                    </h3>
                  </div>
                  <span className={`badge ${activeContractor.risk === 'CRITICAL' ? 'badge-critical' : 'badge-high'}`}>
                    {activeContractor.risk} NEXUS
                  </span>
                </div>

                <div style={{ fontSize: '0.78rem', color: '#b91c1c', fontWeight: 600, background: '#fef2f2', padding: '6px 10px', borderRadius: '4px', marginBottom: '10px' }}>
                  ⚠️ Primary Anomaly: {activeContractor.flag}
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', fontSize: '0.78rem', marginBottom: '12px' }}>
                  <div style={{ background: '#ffffff', padding: '8px', borderRadius: '4px', border: '1px solid #e2e8f0' }}>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.7rem' }}>Cumulative Disbursed</div>
                    <div style={{ fontWeight: 'bold', fontSize: '0.95rem', color: 'var(--primary)' }}>
                      {formatCurrency(activeContractor.totalFunds)}
                    </div>
                  </div>
                  <div style={{ background: '#ffffff', padding: '8px', borderRadius: '4px', border: '1px solid #e2e8f0' }}>
                    <div style={{ color: 'var(--text-muted)', fontSize: '0.7rem' }}>District Allocation Share</div>
                    <div style={{ fontWeight: 'bold', fontSize: '0.95rem', color: '#b91c1c' }}>
                      {activeContractor.sharePct}% Dominance
                    </div>
                  </div>
                </div>

                <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)', lineHeight: 1.45 }}>
                  <strong>Statutory Audit Advisory:</strong> High concentration index (HHI &gt; 4,000) indicates lack of competitive multi-bidder procurement in {activeContractor.mainDistrict}. District Magistrate should verify tender notices in public domain.
                </div>
              </div>
            )}

          </div>

        </div>
      </div>
    </div>
  );
}
