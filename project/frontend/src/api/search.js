import { apiClient } from './client';

/**
 * Perform bounded keyword search across works and alerts.
 * Minimum query length: 2 characters (enforced by backend).
 */
export async function searchEntities(query, limit = 10) {
  if (!query || String(query).trim().length < 2) {
    return {
      query: query || '',
      total_works_found: 0,
      total_alerts_found: 0,
      works: [],
      alerts: [],
    };
  }

  return apiClient('/api/search', {
    q: String(query).trim(),
    limit: Math.min(limit, 50),
  });
}
