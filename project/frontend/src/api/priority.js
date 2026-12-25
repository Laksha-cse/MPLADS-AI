import { apiClient } from './client';

export async function getPriorityQueue({ page = 1, pageSize = 25 } = {}) {
  return apiClient('/api/priority', { page, page_size: pageSize });
}

export async function getTopPriority(limit = 10) {
  return apiClient('/api/priority/top', { limit });
}
