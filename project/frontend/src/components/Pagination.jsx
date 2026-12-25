import React from 'react';
import { ChevronLeft, ChevronRight } from 'lucide-react';

export default function Pagination({ 
  page, 
  currentPage,
  pageSize = 25, 
  total, 
  totalItems,
  onPageChange 
}) {
  const activePage = Number(page || currentPage || 1);
  const totalCount = Number(total ?? totalItems ?? 0);
  const size = Number(pageSize || 25);
  const totalPages = Math.max(1, Math.ceil(totalCount / size));
  const startItem = totalCount === 0 ? 0 : (activePage - 1) * size + 1;
  const endItem = Math.min(activePage * size, totalCount);

  const handlePage = (p) => {
    if (typeof onPageChange === 'function') {
      onPageChange(p);
    }
  };

  if (totalCount <= size && activePage === 1) {
    return (
      <div className="pagination">
        <span className="pagination-info">Showing {startItem}–{endItem} of {totalCount.toLocaleString()} records</span>
      </div>
    );
  }

  return (
    <div className="pagination">
      <span className="pagination-info">
        Showing <strong style={{ color: 'var(--text-main)' }}>{startItem.toLocaleString()}</strong> to{' '}
        <strong style={{ color: 'var(--text-main)' }}>{endItem.toLocaleString()}</strong> of{' '}
        <strong style={{ color: 'var(--text-main)' }}>{totalCount.toLocaleString()}</strong> records (Page {activePage} of {totalPages})
      </span>
      <div className="pagination-controls">
        <button
          type="button"
          className="btn btn-secondary btn-sm"
          onClick={() => handlePage(activePage - 1)}
          disabled={activePage <= 1}
          aria-label="Previous page"
        >
          <ChevronLeft size={16} />
          Previous
        </button>
        <span style={{ fontSize: '0.82rem', padding: '0 8px', fontWeight: 600 }}>
          {activePage} / {totalPages}
        </span>
        <button
          type="button"
          className="btn btn-secondary btn-sm"
          onClick={() => handlePage(activePage + 1)}
          disabled={activePage >= totalPages}
          aria-label="Next page"
        >
          Next
          <ChevronRight size={16} />
        </button>
      </div>
    </div>
  );
}
