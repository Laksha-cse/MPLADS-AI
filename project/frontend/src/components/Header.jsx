import React, { useState, useEffect } from 'react';
import { Search, Sparkles } from 'lucide-react';
import { getHealthStatus } from '../api/summaries';

export default function Header({ onSearch, onOpenCopilot, activePage }) {
  const [query, setQuery] = useState('');
  const [apiOnline, setApiOnline] = useState(null);

  useEffect(() => {
    let mounted = true;
    getHealthStatus()
      .then((data) => {
        if (mounted) setApiOnline(data.status === 'ok' || data.status === 'healthy');
      })
      .catch(() => {
        if (mounted) setApiOnline(false);
      });
    return () => { mounted = false; };
  }, []);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    if (query.trim().length >= 2 && onSearch) {
      onSearch(query.trim());
    }
  };

  return (
    <header className="top-header">
      <div className="header-left">
        <span style={{ fontSize: '0.88rem', fontWeight: 700, color: '#312e81' }}>
          Ministry of Statistics &amp; Programme Implementation (MoSPI) Decision Support
        </span>
      </div>

      <div className="header-right" style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <button
          type="button"
          className="btn-copilot-pill"
          onClick={onOpenCopilot}
          title="Open AI Decision-Support Copilot"
        >
          <Sparkles size={14} className="sparkle-icon" color="#facc15" />
          <span>Ask MPLADS AI</span>
        </button>

        <form onSubmit={handleSearchSubmit} style={{ position: 'relative' }}>
          <input
            type="search"
            className="filter-input"
            style={{ width: '270px', paddingLeft: '34px', fontSize: '0.82rem' }}
            placeholder="Search Project Code (e.g. 91485), title, MP..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            aria-label="Global search input"
          />
          <Search
            size={15}
            style={{ position: 'absolute', left: '12px', top: '10px', color: '#818cf8' }}
            aria-hidden="true"
          />
        </form>

        <div className="health-pill" title={apiOnline ? 'FastAPI Backend Online (127.0.0.1:8000)' : 'Backend Disconnected'}>
          <div className={`health-dot ${apiOnline === false ? 'offline' : ''}`} />
          <span>{apiOnline === null ? 'Connecting...' : apiOnline ? 'API Online' : 'API Offline'}</span>
        </div>
      </div>
    </header>
  );
}
