import React from 'react';
import { AlertOctagon, RefreshCw } from 'lucide-react';

export default function ErrorState({
  title = 'Unable to Load Data',
  message = 'Failed to fetch data from the backend API server.',
  onRetry,
}) {
  return (
    <div className="state-container" role="alert">
      <div style={{ color: 'var(--critical-solid)', marginBottom: '12px' }}>
        <AlertOctagon size={44} aria-hidden="true" />
      </div>
      <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--primary-900)' }}>
        {title}
      </h3>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem', maxWidth: '480px', marginTop: '6px' }}>
        {message}
      </p>
      {onRetry && (
        <button
          className="btn btn-secondary"
          style={{ marginTop: '16px' }}
          onClick={onRetry}
        >
          <RefreshCw size={15} />
          Retry Request
        </button>
      )}
    </div>
  );
}
