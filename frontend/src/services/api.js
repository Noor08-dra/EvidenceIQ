import axios from 'axios';
import { supabase, isSupabaseConfigured } from './supabase';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to automatically attach active Supabase Bearer token
api.interceptors.request.use(
  async (config) => {
    let token = localStorage.getItem('scamshield_token');

    if (isSupabaseConfigured) {
      try {
        const { data: { session } } = await supabase.auth.getSession();
        if (session?.access_token) {
          token = session.access_token;
          localStorage.setItem('scamshield_token', token);
        }
      } catch (err) {
        console.warn('Could not refresh session token:', err);
      }
    }

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for centralized error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const detail = error.response?.data?.detail;

    if (status === 401) {
      // Clear token on 401 Unauthorized
      localStorage.removeItem('scamshield_token');
      localStorage.removeItem('scamshield_user');
    }

    // Standardize user-friendly error message
    const formattedError = {
      status: status || 500,
      message: detail || error.message || 'An unexpected error occurred. Please try again.',
      original: error,
    };

    return Promise.reject(formattedError);
  }
);

export const authService = {
  login: async (email, password) => {
    const response = await api.post('/auth/login', { email, password });
    return response.data;
  },
  signup: async (email, password, full_name) => {
    const response = await api.post('/auth/signup', { email, password, full_name });
    return response.data;
  },
  logout: async () => {
    const response = await api.post('/auth/logout');
    return response.data;
  },
  getCurrentUser: async () => {
    const response = await api.get('/auth/me');
    return response.data;
  },
};

export const caseService = {
  list: async () => {
    const response = await api.get('/cases');
    return response.data.items || response.data;
  },
  get: async (id) => {
    const response = await api.get(`/cases/${id}`);
    return response.data;
  },
  create: async (data) => {
    const response = await api.post('/cases', data);
    return response.data;
  },
  update: async (id, data) => {
    const response = await api.patch(`/cases/${id}`, data);
    return response.data;
  },
  delete: async (id) => {
    const response = await api.delete(`/cases/${id}`);
    return response.data;
  },
  // Case Analysis Methods
  analyzeCase: async (caseId) => {
    const response = await api.post(`/cases/${caseId}/analyze`);
    return response.data;
  },
  getAnalysis: async (caseId) => {
    const response = await api.get(`/cases/${caseId}/analysis`);
    return response.data;
  },
  // Case Report Generation
  generateReport: async (caseId) => {
    const response = await api.get(`/cases/${caseId}/report`, {
      responseType: 'blob', // Important: receive PDF as binary blob
    });
    return response.data;
  },
};

export const evidenceService = {
  list: async (caseId) => {
    const params = caseId ? { case_id: caseId } : {};
    const response = await api.get('/evidence', { params });
    return response.data.items || [];
  },
  listByCase: async (caseId) => {
    const response = await api.get(`/evidence/case/${caseId}`);
    return response.data.items || [];
  },
  upload: async (caseId, file, onProgress) => {
    const formData = new FormData();
    formData.append('case_id', caseId);
    formData.append('file', file);
    const response = await api.post('/evidence/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (event) => {
        if (!onProgress) return;
        if (!event.total) return;
        const percentage = Math.round((event.loaded * 100) / event.total);
        onProgress(Math.min(Math.max(percentage, 0), 100));
      },
    });
    return response.data;
  },
  delete: async (evidenceId) => {
    const response = await api.delete(`/evidence/${evidenceId}`);
    return response.data;
  },
  getSignedUrl: async (evidenceId, expiresIn = 300) => {
    const response = await api.get(`/evidence/${evidenceId}/signed-url`, {
      params: { expires_in: expiresIn },
    });
    return response.data;
  },
};

export const analysisService = {
  trigger: async (caseId) => {
    const response = await api.post('/analysis/trigger', { case_id: caseId });
    return response.data;
  },
  getResults: async (caseId) => {
    const response = await api.get(`/analysis/${caseId}`);
    return response.data;
  },
};

export const reportService = {
  generate: async (caseId, agencyFormat = 'general_cybercrime') => {
    const response = await api.post('/reports/generate', {
      case_id: caseId,
      reporting_agency_format: agencyFormat,
    });
    return response.data;
  },
  get: async (reportId) => {
    const response = await api.get(`/reports/${reportId}`);
    return response.data;
  },
};

export default api;
