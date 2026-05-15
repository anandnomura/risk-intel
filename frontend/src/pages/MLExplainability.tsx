import {
  Box, Typography, Grid, Card, CardContent, Alert, Skeleton, Chip,
  Table, TableHead, TableRow, TableCell, TableBody, LinearProgress,
} from '@mui/material'
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer,
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
} from 'recharts'
import { useMLMetrics } from '../hooks/useApi'
import MetricCard from '../components/MetricCard'

const FEATURE_LABELS: Record<string, string> = {
  criticality: 'Criticality',
  operational_maturity: 'Op Maturity',
  observability_score: 'Observability',
  support_maturity: 'Support',
  deployment_frequency: 'Deploy Freq',
  vendor_dependency_score: 'Vendor Score',
  shared_infrastructure: 'Shared Infra',
  emergency_change: 'Emergency',
  infra_change: 'Infra Change',
  db_change: 'DB Change',
  schema_change: 'Schema Change',
  vendor_dependency: 'Vendor Dep',
  release_size: 'Release Size',
  test_coverage_score: 'Test Coverage',
  observability_ready: 'Obs Ready',
  deployment_window_risk: 'Window Risk',
  prior_incident_count: 'Prior Incidents',
  prior_avg_mttr: 'Prior MTTR',
}

export default function MLExplainability() {
  const { data, isLoading, error } = useMLMetrics()

  if (error) return <Alert severity="error">Failed to load ML metrics</Alert>
  const history = data?.training_history ?? []
  const latest = history[0]

  // Build radar data from latest model's top features
  let radarData: any[] = []
  if (latest?.shap_top_features) {
    try {
      const features = JSON.parse(latest.shap_top_features)
      radarData = features.map((f: any) => ({
        feature: FEATURE_LABELS[f.feature] ?? f.feature,
        importance: Math.round(f.importance * 1000),
      }))
    } catch {}
  }

  const trendData = [...history].reverse().map(h => ({
    version: h.model_version?.slice(-8) ?? '?',
    accuracy: parseFloat((h.training_accuracy * 100).toFixed(1)),
    f1: parseFloat((h.f1_score * 100).toFixed(1)),
    precision: parseFloat((h.precision_score * 100).toFixed(1)),
  }))

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        ML Explainability Dashboard
        <Typography component="span" variant="body2" color="text.secondary" sx={{ ml: 1.5 }}>
          Model performance & feature intelligence
        </Typography>
      </Typography>

      {/* Latest Model KPIs */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={6} md={3}>
          <MetricCard title="Model Accuracy" value={isLoading ? '—' : `${((latest?.training_accuracy ?? 0) * 100).toFixed(1)}%`} color="success" loading={isLoading} />
        </Grid>
        <Grid item xs={6} md={3}>
          <MetricCard title="Precision Score" value={isLoading ? '—' : `${((latest?.precision_score ?? 0) * 100).toFixed(1)}%`} color="primary" loading={isLoading} />
        </Grid>
        <Grid item xs={6} md={3}>
          <MetricCard title="Recall Score" value={isLoading ? '—' : `${((latest?.recall_score ?? 0) * 100).toFixed(1)}%`} color="info" loading={isLoading} />
        </Grid>
        <Grid item xs={6} md={3}>
          <MetricCard title="F1 Score" value={isLoading ? '—' : `${((latest?.f1_score ?? 0) * 100).toFixed(1)}%`} color="warning" loading={isLoading} />
        </Grid>
      </Grid>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        {/* Feature Radar */}
        <Grid item xs={12} md={5}>
          <Card sx={{ height: 360 }}>
            <CardContent sx={{ height: '100%' }}>
              <Typography variant="subtitle1" gutterBottom>Top Feature Importance (Radar)</Typography>
              {isLoading || radarData.length === 0 ? (
                <Skeleton variant="circular" width={240} height={240} sx={{ mx: 'auto', mt: 2 }} />
              ) : (
                <ResponsiveContainer width="100%" height={290}>
                  <RadarChart data={radarData} margin={{ top: 10, right: 30, bottom: 10, left: 30 }}>
                    <PolarGrid stroke="rgba(255,255,255,0.1)" />
                    <PolarAngleAxis dataKey="feature" tick={{ fontSize: 10 }} />
                    <Radar name="Importance" dataKey="importance" stroke="#4FC3F7" fill="#4FC3F7" fillOpacity={0.3} strokeWidth={2} />
                  </RadarChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Performance Trend */}
        <Grid item xs={12} md={7}>
          <Card sx={{ height: 360 }}>
            <CardContent sx={{ height: '100%' }}>
              <Typography variant="subtitle1" gutterBottom>Training Performance Over Time</Typography>
              {isLoading ? <Skeleton variant="rectangular" height={270} /> : (
                <ResponsiveContainer width="100%" height={290}>
                  <LineChart data={trendData} margin={{ top: 5, right: 20, left: -15, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                    <XAxis dataKey="version" tick={{ fontSize: 9 }} />
                    <YAxis domain={[0, 100]} tickFormatter={v => `${v}%`} tick={{ fontSize: 10 }} />
                    <Tooltip formatter={(v: number) => `${v}%`} />
                    <Legend />
                    <Line type="monotone" dataKey="accuracy" name="Accuracy" stroke="#66BB6A" strokeWidth={2} dot={false} />
                    <Line type="monotone" dataKey="f1" name="F1 Score" stroke="#4FC3F7" strokeWidth={2} dot={false} />
                    <Line type="monotone" dataKey="precision" name="Precision" stroke="#FFA726" strokeWidth={2} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Training History Table */}
      <Card>
        <CardContent>
          <Typography variant="subtitle1" gutterBottom>Model Training History</Typography>
          {isLoading ? <Skeleton variant="rectangular" height={200} /> : (
            <Box sx={{ overflowX: 'auto' }}>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Version</TableCell>
                    <TableCell>Accuracy</TableCell>
                    <TableCell>Precision</TableCell>
                    <TableCell>Recall</TableCell>
                    <TableCell>F1 Score</TableCell>
                    <TableCell>Trained At</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {history.map((h: any, i: number) => (
                    <TableRow key={h.model_version} hover>
                      <TableCell>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 700 }}>
                            {h.model_version}
                          </Typography>
                          {i === 0 && <Chip label="LATEST" size="small" color="primary" sx={{ height: 16, fontSize: '0.6rem' }} />}
                        </Box>
                      </TableCell>
                      {[h.training_accuracy, h.precision_score, h.recall_score, h.f1_score].map((v, j) => (
                        <TableCell key={j}>
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                            <LinearProgress
                              variant="determinate" value={(v ?? 0) * 100}
                              color={v >= 0.7 ? 'success' : v >= 0.5 ? 'warning' : 'error'}
                              sx={{ width: 50, height: 4, borderRadius: 2 }}
                            />
                            <Typography variant="caption">{((v ?? 0) * 100).toFixed(1)}%</Typography>
                          </Box>
                        </TableCell>
                      ))}
                      <TableCell>
                        <Typography variant="caption" color="text.secondary">
                          {h.created_at ? new Date(h.created_at).toLocaleString() : '—'}
                        </Typography>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </Box>
          )}
        </CardContent>
      </Card>
    </Box>
  )
}
