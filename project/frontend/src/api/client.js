/**
 * Centralized API Client for MPLADS AI Monitoring System
 * Connects frontend directly to Phase 4A FastAPI backend.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

/**
 * Builds full URL with normalized query parameters
 */
function buildUrl(endpoint, params = {}) {
  const url = new URL(`${API_BASE_URL}${endpoint}`);
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      url.searchParams.append(key, String(value));
    }
  });
  return url.toString();
}

/**
 * Centralized fetch handler with structured error throwing
 */
export async function apiClient(endpoint, params = {}, options = {}) {
  const url = buildUrl(endpoint, params);
  
  try {
    const response = await fetch(url, {
      headers: {
        'Accept': 'application/json',
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    });

    if (!response.ok) {
      let errorData;
      try {
        errorData = await response.json();
      } catch {
        errorData = { message: `HTTP Error ${response.status}: ${response.statusText}` };
      }

      const error = new Error(errorData.message || errorData.detail || `Request failed with status ${response.status}`);
      error.status = response.status;
      error.errorCode = errorData.error || errorData.error_code || 'API_ERROR';
      error.details = errorData.details || null;
      throw error;
    }

    return await response.json();
  } catch (err) {
    if (err.name === 'TypeError' && err.message.includes('fetch')) {
      const netError = new Error('Cannot connect to backend server. Please ensure the API is running at http://127.0.0.1:8000 (python run_api.py).');
      netError.status = 0;
      netError.errorCode = 'NETWORK_OFFLINE';
      throw netError;
    }
    throw err;
  }
}

export { API_BASE_URL };
