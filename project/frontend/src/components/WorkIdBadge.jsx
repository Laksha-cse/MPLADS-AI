import React, { useState } from 'react';
import { Copy, Check, ExternalLink } from 'lucide-react';
import { formatWorkId } from '../utils/formatters';

export default function WorkIdBadge({
  workId,
  showDetails = true,
  showCopy = true,
  onClick = null,
  size = 'md' // 'sm', 'md', 'lg'
}) {
  const [copied, setCopied] = useState(false);
  const info = formatWorkId(workId);

  const handleCopy = (e) => {
    e.stopPropagation();
    if (info.officialCode && navigator?.clipboard) {
      navigator.clipboard.writeText(info.officialCode);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    }
  };

  const isClickable = typeof onClick === 'function';

  return (
    <div
      className={`work-id-badge-container size-${size} ${isClickable ? 'clickable' : ''}`}
      onClick={isClickable ? () => onClick(workId) : undefined}
      title={`Official MoSPI Reference: ${info.officialCode || workId}`}
    >
      <div className="work-id-main-tag">
        <span className="work-id-symbol">#</span>
        <span className="work-id-number">{info.shortId.replace('#', '')}</span>
      </div>

      {showDetails && (info.mpBadge || info.year) && (
        <span className="work-id-meta-pill">
          {info.mpBadge}
          {info.year && size !== 'sm' ? ` • ${info.year}` : ''}
        </span>
      )}

      {showCopy && info.officialCode && (
        <button
          type="button"
          className="work-id-copy-btn"
          onClick={handleCopy}
          title={copied ? 'Copied MoSPI Code!' : `Copy Official Code (${info.officialCode})`}
          aria-label="Copy official work code"
        >
          {copied ? <Check size={12} className="copy-success" /> : <Copy size={12} />}
        </button>
      )}

      {isClickable && (
        <ExternalLink size={12} className="work-id-link-icon" aria-hidden="true" />
      )}
    </div>
  );
}
