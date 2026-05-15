import {
  Box, Typography, Grid, Card, CardContent, Alert, Skeleton,
  Table, TableHead, TableRow, TableCell, TableBody, Chip, Paper,
} from '@mui/material'
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend,
} from 'recharts'
import { useCorrelationDashboard } from '../hooks/useApi'
import MetricCard from '../components/MetricCard'
import CheckCircleIcon from '@mui/icons-material/CheckCircle'
import CancelIcon from '@mui/icons-material/Cancel'

const RCA_COLORS = [
  '#4FC3F7', '#66BB6A', '#FFA726', '#EF5350', '#CE93D8',
  '#80CBC4', '#FFCC02', '#FF7043',
]

const OUTCOME_COLOR = {
  true: 'success',
  false: 'error',
  null: 'default',
} as const

export default function IncidentCorrelation() {
  const { data, isLoading, error } = useCorrelationDashboard()

  if (error) return <Alert severity="error">Failed to load correlation data</Alert>
  const d = data || {}

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Incident Correlation Dashboard
        <Typography component="span" variant="body2" color="text.secondary" sx={{ ml: 1.5 }}>
          Prediction vs actual RCA outcomes
        </Typography>
      </Typography>

      {/* KPIs */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={6} md={3}>
          <MetricCard title="Total Predictions" value={isLoading ? '—' : (d.total_predictions ?? 0).toLocaleString()} color="primary" loading={isLoading} />
        </Grid>
        <Grid item xs={6} md={3}>
          <MetricCard title="Correct Predictions" value={isLoading ? '—' : (d.correct_predictions ?? 0).toLocaleString()} color="success" loading={isLoading} />
        </Grid>
        <Grid item xs={6} md={3}>
          <MetricCard title="Model Accuracy" value={isLoading ? '—' : `${((d.accuracy ?? 0) * 100).toFixed(1)}%`} color="info" loading={isLoading} />
        </Grid>
        <Grid item xs={6} md={3}>
          <MetricCard title="False Negative Rate" value={isLoading ? '—' : `${((d.false_negative_rate ?? 0) * 100).toFixed(1)}%`} color="error" loading={isLoading} />
        </Grid>
      </Grid>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        {/* RCA Distribution */}
        <Grid item xs={12} md={5}>
          <Card sx={{ height: 320 }}>
            <CardContent sx={{ height: '100%' }}>
              <Typography variant="subtitle1" gutterBottom>Actual RCA Distribution</Typography>
              {isLoading ? <Skeleton variant="circular" width={200} height={200} sx={{ mx: 'auto' }} /> : (
                <ResponsiveContainer width="100%" height={260}>
                  <PieChart>
                    <Pie data={d.rca_distribution ?? []} dataKey="count" nameKey="category" cx="50%" cy="50%" outerRadius={90} label={({ category }) => category?.replace(/_/g, ' ')}>
                      {(d.rca_distribution ?? []).map((_: any, i: number) => (
                        <Cell key={i} fill={RCA_COLORS[i % RCA_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Accuracy Trend */}
        <Grid item xs={12} md={7}>
          <Card sx={{ height: 320 }}>
            <CardContent sx={{ height: '100%' }}>
              <Typography variant="subtitle1" gutterBottom>Model Accuracy Trend (6 Months)</Typography>
              {isLoading ? <Skeleton variant="rectangular" height={240} /> : (
                <ResponsiveContainer width="100%" height={250}>
                  <LineChart data={d.accuracy_trend ?? []} margin={{ top: 5, right: 20, left: -15, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                    <XAxis dataKey="month" tick={{ fontSize: 10 }} />
                    <YAxis domain={[0, 1]} tickFormatter={v => `${(v * 100).toFixed(0)}%`} tick={{ fontSize: 10 }} />
                    <Tooltip formatter={(v: number) => `${(v * 100).toFixed(1)}%`} />
                    <Line type="monotone" dataKey="accuracy" name="Accuracy" stroke="#66BB6A" strokeWidth={2.5} dot={{ r: 3 }} />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Recent Outcomes Table */}
      <Card>
        <CardContent>
          <Typography variant="subtitle1" gutterBottom>Recent Prediction Outcomes</Typography>
          {isLoading ? <Skeleton variant="rectangular" height={300} /> : (
            <Box sx={{ overflowX: 'auto' }}>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Change ID</TableCell>
                    <TableCell>Predicted RCA</TableCell>
                    <TableCell>Actual RCA</TableCell>
                    <TableCell>Outcome</TableCell>
                    <TableCell>Timestamp</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {(d.recent_outcomes ?? []).map((o: any) => (
                    <TableRow key={o.change_id} hover>
                      <TableCell>
                        <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 600 }}>
                          {o.change_id}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Chip label={o.predicted?.replace(/_/g, ' ') ?? '—'} size="small" variant="outlined" />
                      </TableCell>
                      <TableCell>
                        <Chip label={o.actual?.replace(/_/g, ' ') ?? 'Pending'} size="small" color={o.actual ? 'default' : 'default'} />
                      </TableCell>
                      <TableCell>
                        {o.correct === null ? (
                          <Chip label="Pending" size="small" />
                        ) : o.correct ? (
                          <Chip icon={<CheckCircleIcon />} label="Correct" size="small" color="success" />
                        ) : (
                          <Chip icon={<CancelIcon />} label="Incorrect" size="small" color="error" />
                        )}
                      </TableCell>
                      <TableCell>
                        <Typography variant="caption" color="text.secondary">
                          {o.created_at ? new Date(o.created_at).toLocaleString() : '—'}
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
