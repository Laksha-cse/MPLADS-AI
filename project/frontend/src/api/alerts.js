import { apiClient } from './client';

/**
 * Fetch paginated list of alerts with multi-dimensional filtering.
 */
export async function getAlerts({
  page = 1,
  pageSize = 25,
  alertType = null,
  severity = null,
  state = null,
  district = null,
  actionUrgency = null,
  workId = null,
} = {}) {
  const params = {
    page,
    page_size: pageSize,
  };
  if (alertType) params.alert_type = alertType;
  if (severity) params.severity = severity;
  if (state) params.state = state;
  if (district) params.district = district;
  if (actionUrgency) params.action_urgency = actionUrgency;
  if (workId) params.work_id = workId;

  return apiClient('/api/alerts', params);
}

/**
 * Fetch detailed alert review dossier by alert ID.
 */
export async function getAlertDetail(alertId) {
  return apiClient(`/api/alerts/${encodeURIComponent(alertId)}`);
}

/**
 * Fetch granular empirical evidence items for an alert.
 */
export async function getAlertEvidence(alertId) {
  return apiClient(`/api/alerts/${encodeURIComponent(alertId)}/evidence`);
}

/**
 * Fetch sequenced administrative action directives for an alert.
 */
export async function getAlertActions(alertId) {
  return apiClient(`/api/alerts/${encodeURIComponent(alertId)}/actions`);
}
