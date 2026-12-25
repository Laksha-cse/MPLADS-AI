/**
 * Formatting utilities for clean, human-readable government entity presentation.
 * Transforms raw bureaucratic strings into elegant, memorable identifiers.
 */

/**
 * Parses and formats raw MPLADS Work IDs into human-friendly codes.
 * E.g., 'WS/MP847/2025-2026/91485' -> shortId: 'WRK-91485', displayCode: '#WRK-91485'
 * E.g., 'SURR_REC_LO_00012' -> shortId: 'PROP-00012', displayCode: '#PROP-00012'
 */
export function formatWorkId(workId) {
  if (!workId) {
    return {
      shortId: 'N/A',
      displayCode: '#N/A',
      mpBadge: '',
      year: '',
      officialCode: '',
      isSurrogate: false
    };
  }

  const str = String(workId).trim();

  // Pattern 1: Standard Sanctioned Work (WS/MP{code}/{fy}/{serial})
  const match = str.match(/WS\/MP(\d+)\/(\d{4}-\d{4})\/(\d+)/i);
  if (match) {
    const [, mpNum, fy, serial] = match;
    const shortFy = fy.replace(/^(\d{4})-\d{2}(\d{2})$/, '$1-$2'); // '2025-2026' -> '2025-26'
    return {
      shortId: `WRK-${serial}`,
      displayCode: `#WRK-${serial}`,
      mpBadge: `MP-${mpNum}`,
      year: shortFy,
      officialCode: str,
      serial,
      isSurrogate: false
    };
  }

  // Pattern 2: Surrogate Proposal (SURR_REC_{CHAMBER}_{serial})
  const surrMatch = str.match(/SURR_REC_([A-Z]{2})_(\d+)/i);
  if (surrMatch) {
    const [, chamber, serial] = surrMatch;
    return {
      shortId: `PROP-${serial}`,
      displayCode: `#PROP-${serial}`,
      mpBadge: chamber === 'LO' ? 'Lok Sabha' : 'Rajya Sabha',
      year: 'Proposal',
      officialCode: str,
      serial,
      isSurrogate: true
    };
  }

  // Pattern 3: Fallback - extract last numeric or alphanumeric token
  const parts = str.split(/[/_-]/).filter(Boolean);
  const lastPart = parts[parts.length - 1] || str;
  return {
    shortId: `WRK-${lastPart}`,
    displayCode: `#WRK-${lastPart}`,
    mpBadge: '',
    year: '',
    officialCode: str,
    serial: lastPart,
    isSurrogate: false
  };
}

/**
 * Formats monetary amounts into Indian Rupee formatting (Lakhs / Crores).
 */
export function formatCurrency(amount, withSymbol = true) {
  if (amount === null || amount === undefined || isNaN(amount)) return 'N/A';
  const val = Number(amount);
  const symbol = withSymbol ? '₹' : '';

  if (val >= 10000000) {
    return `${symbol}${(val / 10000000).toFixed(2)} Cr`;
  }
  if (val >= 100000) {
    return `${symbol}${(val / 100000).toFixed(2)} Lakh`;
  }
  return `${symbol}${val.toLocaleString('en-IN')}`;
}

/**
 * Formats duration days into friendly human text.
 */
export function formatDays(days) {
  if (days === null || days === undefined || isNaN(days)) return 'N/A';
  const d = Math.round(Number(days));
  if (d === 1) return '1 day';
  if (d < 30) return `${d} days`;
  if (d < 365) return `${d} days (~${Math.round(d / 30)} mo)`;
  const yrs = (d / 365).toFixed(1);
  return `${d} days (~${yrs} yrs)`;
}

/**
 * Formats machine review priority codes (e.g. 'P1_CRITICAL_MULTI_SIGNAL')
 * into human-readable executive badges without ugly database underscores.
 */
export function formatReviewPriority(priority) {
  if (!priority) {
    return { code: 'P1', label: 'Critical Review', short: 'P1 Critical', tier: 'critical' };
  }
  const p = String(priority).toUpperCase().trim();
  if (p.includes('P1_CRITICAL_MULTI') || p === 'P1_CRITICAL_MULTI_SIGNAL') {
    return { code: 'P1', label: 'P1 • Multi-Signal', short: 'P1 Multi-Signal', tier: 'critical' };
  }
  if (p.includes('P1_CRITICAL_SINGLE') || p === 'P1_CRITICAL_SINGLE_SIGNAL') {
    return { code: 'P1', label: 'P1 • Single-Signal', short: 'P1 Single-Signal', tier: 'critical' };
  }
  if (p.includes('P2_HIGH_MULTI') || p === 'P2_HIGH_MULTI_SIGNAL') {
    return { code: 'P2', label: 'P2 • Multi-Signal', short: 'P2 Multi-Signal', tier: 'high' };
  }
  if (p.includes('P3_HIGH_SINGLE') || p === 'P3_HIGH_SINGLE_SIGNAL') {
    return { code: 'P3', label: 'P3 • Single-Signal', short: 'P3 Single-Signal', tier: 'high' };
  }
  if (p.includes('P4_MEDIUM') || p === 'P4_MEDIUM_REVIEW') {
    return { code: 'P4', label: 'P4 • Medium Review', short: 'P4 Standard', tier: 'medium' };
  }
  if (p.includes('P5_LOW') || p === 'P5_LOW_REVIEW') {
    return { code: 'P5', label: 'P5 • Routine Review', short: 'P5 Routine', tier: 'low' };
  }
  if (p.includes('P6_INFO') || p === 'P6_INFORMATIONAL') {
    return { code: 'P6', label: 'P6 • Informational', short: 'P6 Info', tier: 'slate' };
  }
  if (p.includes('P7_INSUFFICIENT') || p === 'P7_INSUFFICIENT_EVIDENCE') {
    return { code: 'P7', label: 'P7 • Evidence Gap', short: 'P7 Gap', tier: 'slate' };
  }
  // Generic fallback: clean up underscores
  const clean = p.replace(/_/g, ' ');
  return { code: p.split('_')[0] || 'P1', label: clean, short: clean, tier: 'critical' };
}
