import React from 'react';
import { SearchX } from 'lucide-react';

export default function EmptyState({
  title = 'No Records Found',
  message = 'No works or alerts match the selected filter criteria.',
  onClearFilters,
}) {
  return (
    <div className="state-container">
      <div style={{ color: 'var(--text-light)', marginBottom: '12px' }}>
        <SearchX size={44} aria-hidden="true" />
      </div>
      <h3 style={{ fontSize: '1.05rem', fontWeight: 600, color: 'var(--primary-900)' }}>
        {title}
      </h3>
      <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', maxWidth: '440px', marginTop: '4px' }}>
        {message}
      </p>
      {onClearFilters && (
        <button
          className="btn btn-secondary btn-sm"
          style={{ marginTop: '14px' }}
          onClick={onClearFilters}
        >
          Reset Filters
        </button>
      )}
    </div>
  );
}
