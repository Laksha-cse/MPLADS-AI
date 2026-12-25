import { apiClient } from './client';

export function analyseProject(project) {
  return apiClient('/api/projects/analyse', {}, {
    method: 'POST',
    body: JSON.stringify(project),
  });
}
