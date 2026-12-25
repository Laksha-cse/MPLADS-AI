import { apiClient } from './client';

/**
 * Fetch paginated list of MPLADS works with multi-dimensional filtering.
 */
export async function getWorks({
  page = 1,
  pageSize = 25,
  state = null,
  district = null,
  status = null,
  riskTier = null,
  hasAlerts = null,
} = {}) {
  const params = {
    page,
    page_size: pageSize,
  };
  if (state) params.state = state;
  if (district) params.district = district;
  if (status) params.status = status;
  if (riskTier) params.risk_tier = riskTier;
  if (hasAlerts !== null && hasAlerts !== undefined) params.has_alerts = hasAlerts;

  return apiClient('/api/works', params);
}

/**
 * Fetch 360-degree comprehensive detail dossier for a single work ID.
 * Supports slashes in work ID via FastAPI path routing.
 */
export async function getWorkDetail(workId) {
  // Slashes in work_id can be passed directly as path
  const sanitizedId = String(workId).trim();
  return apiClient(`/api/works/${sanitizedId}`);
}
