import axios from 'axios'

const BASE = import.meta.env.VITE_API_URL || '/api'

const api = axios.create({
  baseURL: BASE,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

// ─── Applications ─────────────────────────────────────────────────────────────
export const fetchApps = () => api.get('/apps').then(r => r.data)
export const fetchApp = (id: string) => api.get(`/apps/${id}`).then(r => r.data)

// ─── Changes ──────────────────────────────────────────────────────────────────
export const fetchChanges = (params?: { limit?: number; offset?: number; risk_category?: string }) =>
  api.get('/changes', { params }).then(r => r.data)
export const fetchChange = (id: string) => api.get(`/changes/${id}`).then(r => r.data)
export const generateChange = (appId?: string) =>
  api.post('/changes/generate', null, { params: appId ? { app_id: appId } : {} }).then(r => r.data)

// ─── Incidents ────────────────────────────────────────────────────────────────
export const fetchIncidents = (params?: { limit?: number; severity?: string }) =>
  api.get('/incidents', { params }).then(r => r.data)
export const generateIncident = (changeId: string) =>
  api.post('/incidents/generate', null, { params: { change_id: changeId } }).then(r => r.data)

// ─── Predictions ──────────────────────────────────────────────────────────────
export const fetchPrediction = (changeId: string) =>
  api.get(`/predictions/${changeId}`).then(r => r.data)

// ─── SHAP ─────────────────────────────────────────────────────────────────────
export const fetchSHAP = (changeId: string) =>
  api.get(`/shap/${changeId}`).then(r => r.data)

// ─── Dashboard ────────────────────────────────────────────────────────────────
export const fetchExecutiveDashboard = () => api.get('/dashboard/executive').then(r => r.data)
export const fetchCorrelationDashboard = () => api.get('/dashboard/correlation').then(r => r.data)
export const fetchHeatmap = () => api.get('/dashboard/heatmap').then(r => r.data)
export const fetchMLMetrics = () => api.get('/dashboard/ml-metrics').then(r => r.data)

// ─── Simulation ───────────────────────────────────────────────────────────────
export const startSimulation = () => api.post('/simulation/start').then(r => r.data)
export const stopSimulation = () => api.post('/simulation/stop').then(r => r.data)
export const resetSimulation = () => api.post('/simulation/reset').then(r => r.data)
export const fetchSimulationStatus = () => api.get('/simulation/status').then(r => r.data)

export default api
