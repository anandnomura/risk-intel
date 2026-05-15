import { create } from 'zustand'

interface SimulationState {
  running: boolean
  setRunning: (v: boolean) => void
}

interface UIState {
  selectedChangeId: string | null
  setSelectedChangeId: (id: string | null) => void
  sidebarOpen: boolean
  setSidebarOpen: (v: boolean) => void
}

export const useSimulationStore = create<SimulationState>(set => ({
  running: true,
  setRunning: (v) => set({ running: v }),
}))

export const useUIStore = create<UIState>(set => ({
  selectedChangeId: null,
  setSelectedChangeId: (id) => set({ selectedChangeId: id }),
  sidebarOpen: true,
  setSidebarOpen: (v) => set({ sidebarOpen: v }),
}))
