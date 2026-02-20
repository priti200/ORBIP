/**
 * API client for ORBIP backend
 */

import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// analytics endpoints
export const getServiceRiskRanking = () =>
  api.get('/analytics/service-risk-ranking');

export const getSLACompliance = () =>
  api.get('/analytics/sla-compliance');

export const getFinancialImpact = () =>
  api.get('/analytics/financial-impact');

export const getProblemPriorityMatrix = () =>
  api.get('/analytics/problem-priority-matrix');

export const getROIAnalysis = () =>
  api.get('/analytics/roi-analysis');

export const getMonthlyIncidentTrend = (months = 6) =>
  api.get(`/analytics/monthly-incident-trend?months=${months}`);

// reports
export const getExecutiveSummary = (days = 90) =>
  api.get(`/reports/executive-summary?days=${days}`);

// services
export const getServices = () =>
  api.get('/services/');

export const getService = (id) =>
  api.get(`/services/${id}`);

export const createService = (data) =>
  api.post('/services/', data);

// incidents
export const getIncidents = (params = {}) =>
  api.get('/incidents/', { params });

export const getIncident = (id) =>
  api.get(`/incidents/${id}`);

export const createIncident = (data) =>
  api.post('/incidents/', data);

// preventive actions
export const getPreventiveActions = () =>
  api.get('/preventive-actions/');

export const createPreventiveAction = (data) =>
  api.post('/preventive-actions/', data);

// admin
export const getSystemStats = () =>
  api.get('/admin/stats');

export const recalculateAllIncidents = () =>
  api.post('/admin/recalculate-all-incidents');

export const autoClusterIncidents = () =>
  api.post('/admin/auto-cluster-incidents');

export default api;
