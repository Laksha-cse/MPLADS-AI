import React from 'react';
import { 
  LayoutDashboard, 
  ShieldAlert, 
  BellRing, 
  FileSearch, 
  MapPin, 
  Search, 
  BookOpen, 
  Landmark,
  Sliders,
  Target,
  ClipboardPenLine
} from 'lucide-react';

export default function Sidebar({ activePage, setActivePage }) {
  const navItems = [
    { id: 'dashboard', label: 'Executive Dashboard', icon: LayoutDashboard },
    { id: 'priority-projects', label: 'Highest-Priority Projects', icon: Target },
    { id: 'risk-monitoring', label: 'Risk Monitoring', icon: ShieldAlert },
    { id: 'alerts', label: 'Alert Center', icon: BellRing },
    { id: 'work', label: 'Work Investigation', icon: FileSearch },
    { id: 'analyse-project', label: 'Analyse a Project', icon: ClipboardPenLine },
    { id: 'geography', label: 'Geographic Analysis', icon: MapPin },
    { id: 'simulator', label: 'Policy Sandbox', icon: Sliders },
    { id: 'search', label: 'Global Search', icon: Search },
    { id: 'methodology', label: 'Audit Methodology', icon: BookOpen },
  ];

  return (
    <aside className="sidebar" aria-label="Main Navigation">
      <div className="sidebar-header">
        <div className="sidebar-title">
          <Landmark size={22} style={{ color: '#c084fc' }} />
          <span>MPLADS AI</span>
        </div>
        <div className="sidebar-subtitle">Risk Intelligence Portal</div>
      </div>

      <nav className="sidebar-nav">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activePage === item.id;
          return (
            <button
              key={item.id}
              className={`nav-link ${isActive ? 'active' : ''}`}
              onClick={() => setActivePage(item.id)}
              style={{ width: '100%', textAlign: 'left', background: 'none', border: 'none' }}
              aria-current={isActive ? 'page' : undefined}
            >
              <Icon size={18} aria-hidden="true" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <div>MoSPI Decision Support</div>
        <div style={{ marginTop: '2px', color: '#64748b' }}>Decision-Support Engine v1.0</div>
      </div>
    </aside>
  );
}

