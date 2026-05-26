import api from './api';

export const getExperiments = (params) => api.get('/experiments', { params });
export const getExperiment = (id) => api.get(`/experiments/${id}`);
export const createExperiment = (data) => api.post('/experiments', data);
export const deleteExperiment = (id) => api.delete(`/experiments/${id}`);
export const getTrainingLogs = (id, stepInterval = 1) =>
  api.get(`/experiments/${id}/training-logs`, { params: { step_interval: stepInterval } });
export const getEvalResults = (id) => api.get(`/experiments/${id}/eval-results`);
export const getEvalSamples = (id, params) => api.get(`/experiments/${id}/eval-samples`, { params });
export const getComparison = (ids) => api.get('/compare', { params: { ids: ids.join(',') } });
export const getMetrics = () => api.get('/metrics/summary');
