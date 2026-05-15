import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import {
  fetchApps, fetchChanges, fetchIncidents, fetchExecutiveDashboard,
  fetchCorrelationDashboard, fetchHeatmap, fetchMLMetrics,
  fetchPrediction, fetchSHAP, generateChange, generateIncident,
  startSimulation, stopSimulation, fetchSimulationStatus,
} from '../services/api'

export const useApps = () => useQuery({ queryKey: ['apps'], queryFn: fetchApps })

export const useChanges = (params?: { limit?: number; risk_category?: string }) =>
  useQuery({ queryKey: ['changes', params], queryFn: () => fetchChanges(params), refetchInterval: 20000 })

export const useIncidents = (params?: { limit?: number; severity?: string }) =>
  useQuery({ queryKey: ['incidents', params], queryFn: () => fetchIncidents(params), refetchInterval: 20000 })

export const useExecutiveDashboard = () =>
  useQuery({ queryKey: ['dashboard-executive'], queryFn: fetchExecutiveDashboard, refetchInterval: 15000 })

export const useCorrelationDashboard = () =>
  useQuery({ queryKey: ['dashboard-correlation'], queryFn: fetchCorrelationDashboard, refetchInterval: 20000 })

export const useHeatmap = () =>
  useQuery({ queryKey: ['heatmap'], queryFn: fetchHeatmap, refetchInterval: 30000 })

export const useMLMetrics = () =>
  useQuery({ queryKey: ['ml-metrics'], queryFn: fetchMLMetrics, refetchInterval: 60000 })

export const usePrediction = (changeId: string | null) =>
  useQuery({ queryKey: ['prediction', changeId], queryFn: () => fetchPrediction(changeId!), enabled: !!changeId })

export const useSHAP = (changeId: string | null) =>
  useQuery({ queryKey: ['shap', changeId], queryFn: () => fetchSHAP(changeId!), enabled: !!changeId })

export const useSimulationStatus = () =>
  useQuery({ queryKey: ['sim-status'], queryFn: fetchSimulationStatus, refetchInterval: 10000 })

export const useGenerateChange = () => {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (appId?: string) => generateChange(appId),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['changes'] })
      qc.invalidateQueries({ queryKey: ['dashboard-executive'] })
    },
  })
}

export const useStartSimulation = () => {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: startSimulation,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['sim-status'] }),
  })
}

export const useStopSimulation = () => {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: stopSimulation,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['sim-status'] }),
  })
}
