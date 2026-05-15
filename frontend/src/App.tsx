import { useState, useMemo } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { ThemeProvider, CssBaseline } from '@mui/material'
import { createAppTheme } from './theme'
import MainLayout from './layouts/MainLayout'
import ExecutiveDashboard from './pages/ExecutiveDashboard'
import CABConsole from './pages/CABConsole'
import IncidentCorrelation from './pages/IncidentCorrelation'
import MLExplainability from './pages/MLExplainability'
import RiskHeatmap from './pages/RiskHeatmap'

export default function App() {
  const [mode, setMode] = useState<'dark' | 'light'>('dark')
  const theme = useMemo(() => createAppTheme(mode), [mode])
  const toggleTheme = () => setMode(m => m === 'dark' ? 'light' : 'dark')

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <MainLayout onToggleTheme={toggleTheme} mode={mode}>
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<ExecutiveDashboard />} />
          <Route path="/cab" element={<CABConsole />} />
          <Route path="/correlation" element={<IncidentCorrelation />} />
          <Route path="/explainability" element={<MLExplainability />} />
          <Route path="/heatmap" element={<RiskHeatmap />} />
        </Routes>
      </MainLayout>
    </ThemeProvider>
  )
}
