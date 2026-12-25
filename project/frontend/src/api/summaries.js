import { apiClient } from './client';

export async function getOverviewSummary() {
  return apiClient('/api/summary/overview');
}

export async function getStateSummaries() {
  return apiClient('/api/summary/states');
}

export async function getDistrictSummaries(state = null) {
  const params = state ? { state } : {};
  return apiClient('/api/summary/districts', params);
}

export async function getAlertTypeSummaries() {
  return apiClient('/api/summary/alert-types');
}

export async function getHealthStatus() {
  return apiClient('/api/health');
}

export async function getDataHealthStatus() {
  return apiClient('/api/health/data');
}
