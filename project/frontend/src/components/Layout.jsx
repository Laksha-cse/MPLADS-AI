import React from 'react';
import Sidebar from './Sidebar';
import Header from './Header';
import GovernanceDisclaimer from './GovernanceDisclaimer';
import SurveillanceTicker from './SurveillanceTicker';

export default function Layout({ 
  children, 
  activePage, 
  setActivePage, 
  onGlobalSearch,
  onOpenCopilot 
}) {
  return (
    <div className="app-container">
      <Sidebar activePage={activePage} setActivePage={setActivePage} />
      
      <div className="main-wrapper">
        <SurveillanceTicker />

        <Header 
          activePage={activePage} 
          onOpenCopilot={onOpenCopilot}
          onSearch={(query) => {
            if (onGlobalSearch) onGlobalSearch(query);
            setActivePage('search');
          }} 
        />

        <main className="content-area">
          {children}

          <GovernanceDisclaimer />
        </main>
      </div>
    </div>
  );
}
