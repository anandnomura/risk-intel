import { Grid, Typography, Box, Card, CardContent, Skeleton, Alert } from '@mui/material'
import { useExecutiveDashboard } from '../hooks/useApi'
import MetricCard from '../components/MetricCard'
import {
  AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend,
} from 'recharts'
import AssessmentIcon from '@mui/icons-material/Assessment'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import WarningIcon from '@mui/icons-material/Warning'
import SpeedIcon from '@mui/icons-material/Speed'
import PsychologyIcon from '@mui/icons-material/Psychology'
import AccessTimeIcon from '@mui/icons-material/AccessTime'
import SavingsIcon from '@mui/icons-material/Savings'
import SecurityIcon from '@mui/icons-material/Security'

export default function ExecutiveDashboard() {
  const { data, isLoading, error } = useExecutiveDashboard()

  if (error) return <Alert severity="error">Failed to load dashboard — is the backend running?</Alert>

  const d = data || {}

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Executive Overview
        <Typography component="span" variant="body2" color="text.secondary" sx={{ ml: 1.5 }}>
          Live enterprise release intelligence
        </Typography>
      </Typography>

      {/* KPI Row */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        {[
          { title: 'Total Releases', value: isLoading ? '—' : (d.total_releases ?? 0).toLocaleString(), icon: <AssessmentIcon />, color: 'primary' as const },
          { title: 'Change Success Rate', value: isLoading ? '—' : `${((d.change_success_rate ?? 0) * 100).toFixed(1)}%`, icon: <CheckCircleIcon />, color: 'success' as const },
          { title: 'Predicted High Risk', value: isLoading ? '—' : (d.predicted_high_risk ?? 0).toLocaleString(), icon: <WarningIcon />, color: 'error' as const },
          { title: 'Incidents (30d)', value: isLoading ? '—' : (d.incident_count_30d ?? 0).toLocaleString(), icon: <SecurityIcon />, color: 'warning' as const },
          { title: 'Avg MTTR', value: isLoading ? '—' : `${Math.round(d.avg_mttr_minutes ?? 0)}m`, icon: <AccessTimeIcon />, color: 'info' as const },
          { title: 'Model Accuracy', value: isLoading ? '—' : `${((d.model_accuracy ?? 0) * 100).toFixed(1)}%`, icon: <PsychologyIcon />, color: 'primary' as const },
          { title: 'Stability Score', value: isLoading ? '—' : `${(d.operational_stability_score ?? 0).toFixed(0)}`, icon: <SpeedIcon />, color: 'success' as const },
          { title: 'Dev Hours Saved', value: isLoading ? '—' : `${(d.developer_hours_saved ?? 0).toLocaleString()}h`, icon: <SavingsIcon />, color: 'success' as const },
        ].map(m => (
          <Grid item xs={12} sm={6} md={3} key={m.title}>
            <MetricCard {...m} loading={isLoading} />
          </Grid>
        ))}
      </Grid>

      {/* Charts Row */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        {/* Risk Trend */}
        <Grid item xs={12} md={8}>
          <Card sx={{ height: 300 }}>
            <CardContent sx={{ height: '100%' }}>
              <Typography variant="subtitle1" gutterBottom>Release Risk Trend (12 Weeks)</Typography>
              {isLoading ? <Skeleton variant="rectangular" height={220} /> : (
                <ResponsiveContainer width="100%" height={230}>
                  <AreaChart data={d.risk_trend ?? []} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                    <defs>
                      <linearGradient id="highGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#EF5350" stopOpacity={0.4} />
                        <stop offset="95%" stopColor="#EF5350" stopOpacity={0} />
                      </linearGradient>
                      <linearGradient id="medGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#FFA726" stopOpacity={0.4} />
                        <stop offset="95%" stopColor="#FFA726" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                    <XAxis dataKey="week" tick={{ fontSize: 10 }} />
                    <YAxis tick={{ fontSize: 10 }} />
                    <Tooltip />
                    <Legend />
                    <Area type="monotone" dataKey="high" name="High Risk" stroke="#EF5350" fill="url(#highGrad)" strokeWidth={2} />
                    <Area type="monotone" dataKey="medium" name="Medium Risk" stroke="#FFA726" fill="url(#medGrad)" strokeWidth={2} />
                    <Area type="monotone" dataKey="low" name="Low Risk" stroke="#66BB6A" fill="none" strokeWidth={2} />
                  </AreaChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Incident Trend */}
        <Grid item xs={12} md={4}>
          <Card sx={{ height: 300 }}>
            <CardContent sx={{ height: '100%' }}>
              <Typography variant="subtitle1" gutterBottom>Incident Trend (12 Weeks)</Typography>
              {isLoading ? <Skeleton variant="rectangular" height={220} /> : (
                <ResponsiveContainer width="100%" height={230}>
                  <BarChart data={d.incident_trend ?? []} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                    <XAxis dataKey="week" tick={{ fontSize: 10 }} />
                    <YAxis tick={{ fontSize: 10 }} />
                    <Tooltip />
                    <Bar dataKey="count" name="Incidents" fill="#EF5350" radius={[3, 3, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Top Risky Apps */}
      <Card>
        <CardContent>
          <Typography variant="subtitle1" gutterBottom>Top 5 Applications by Incident Volume</Typography>
          {isLoading ? <Skeleton variant="rectangular" height={180} /> : (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart
                layout="vertical"
                data={d.top_risky_apps ?? []}
                margin={{ top: 0, right: 30, left: 10, bottom: 0 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="app_name" tick={{ fontSize: 11 }} width={160} />
                <Tooltip />
                <Bar dataKey="incident_count" name="Incidents" fill="#4FC3F7" radius={[0, 3, 3, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </CardContent>
      </Card>
    </Box>
  )
}
