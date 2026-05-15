import {
  Box, Typography, Grid, Card, CardContent, Alert, Skeleton, Chip,
  LinearProgress, Tooltip, alpha, useTheme, TextField, MenuItem,
} from '@mui/material'
import { useState } from 'react'
import { useHeatmap } from '../hooks/useApi'

const TIER_COLOR: Record<string, string> = {
  tier1: '#EF5350',
  tier2: '#FFA726',
  tier3: '#66BB6A',
}

const MATURITY_LABEL: Record<number, string> = {
  1: 'Critical Gap',
  2: 'Developing',
  3: 'Capable',
  4: 'Mature',
  5: 'Optimized',
}

function RiskCell({ score }: { score: number }) {
  const theme = useTheme()
  const color = score >= 0.6 ? theme.palette.error.main : score >= 0.35 ? theme.palette.warning.main : theme.palette.success.main
  return (
    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
      <Box sx={{ width: 10, height: 10, borderRadius: '50%', bgcolor: color, flexShrink: 0 }} />
      <LinearProgress
        variant="determinate" value={score * 100}
        sx={{
          flexGrow: 1, height: 6, borderRadius: 3,
          bgcolor: alpha(color, 0.15),
          '& .MuiLinearProgress-bar': { bgcolor: color, borderRadius: 3 },
        }}
      />
      <Typography variant="caption" sx={{ minWidth: 35, fontWeight: 700, color }}>
        {(score * 100).toFixed(0)}
      </Typography>
    </Box>
  )
}

function MaturityBar({ value }: { value: number }) {
  const theme = useTheme()
  const color = value >= 4 ? theme.palette.success.main : value >= 3 ? theme.palette.warning.main : theme.palette.error.main
  return (
    <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
      {Array.from({ length: 5 }).map((_, i) => (
        <Box
          key={i}
          sx={{
            width: 12, height: 12, borderRadius: 1,
            bgcolor: i < value ? color : alpha(color, 0.2),
          }}
        />
      ))}
    </Box>
  )
}

export default function RiskHeatmap() {
  const { data, isLoading, error } = useHeatmap()
  const [filter, setFilter] = useState('all')
  const [sortBy, setSortBy] = useState('incident_count')
  const theme = useTheme()

  if (error) return <Alert severity="error">Failed to load heatmap data</Alert>

  const apps: any[] = data?.apps ?? []
  const filtered = apps
    .filter(a => filter === 'all' || a.app_tier === filter)
    .sort((a, b) => {
      if (sortBy === 'incident_count') return b.incident_count - a.incident_count
      if (sortBy === 'max_risk_score') return b.max_risk_score - a.max_risk_score
      if (sortBy === 'criticality') return b.criticality - a.criticality
      return 0
    })

  return (
    <Box>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h5">
          Enterprise Risk Heatmap
          <Typography component="span" variant="body2" color="text.secondary" sx={{ ml: 1.5 }}>
            Application risk posture across the portfolio
          </Typography>
        </Typography>
        <Box sx={{ display: 'flex', gap: 1.5 }}>
          <TextField
            select size="small" label="Tier" value={filter}
            onChange={e => setFilter(e.target.value)} sx={{ minWidth: 100 }}
          >
            <MenuItem value="all">All Tiers</MenuItem>
            <MenuItem value="tier1">Tier 1</MenuItem>
            <MenuItem value="tier2">Tier 2</MenuItem>
            <MenuItem value="tier3">Tier 3</MenuItem>
          </TextField>
          <TextField
            select size="small" label="Sort by" value={sortBy}
            onChange={e => setSortBy(e.target.value)} sx={{ minWidth: 130 }}
          >
            <MenuItem value="incident_count">Incident Count</MenuItem>
            <MenuItem value="max_risk_score">Risk Score</MenuItem>
            <MenuItem value="criticality">Criticality</MenuItem>
          </TextField>
        </Box>
      </Box>

      {/* Summary Row */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        {[
          { label: 'Total Apps', value: apps.length, color: 'primary.main' },
          { label: 'Tier 1 Critical', value: apps.filter(a => a.app_tier === 'tier1').length, color: 'error.main' },
          { label: 'High Risk Apps', value: apps.filter(a => a.max_risk_score >= 0.6).length, color: 'warning.main' },
          { label: 'Total Incidents', value: apps.reduce((s, a) => s + a.incident_count, 0), color: 'info.main' },
        ].map(s => (
          <Grid item xs={6} md={3} key={s.label}>
            <Card>
              <CardContent sx={{ py: '12px !important' }}>
                <Typography variant="caption" color="text.secondary" sx={{ textTransform: 'uppercase', fontWeight: 600, letterSpacing: '0.05em', fontSize: '0.7rem' }}>
                  {s.label}
                </Typography>
                <Typography variant="h4" sx={{ fontWeight: 800, color: s.color }}>{s.value}</Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Heatmap Grid */}
      {isLoading ? (
        <Grid container spacing={2}>
          {Array.from({ length: 12 }).map((_, i) => (
            <Grid item xs={12} sm={6} md={4} key={i}>
              <Skeleton variant="rectangular" height={140} sx={{ borderRadius: 2 }} />
            </Grid>
          ))}
        </Grid>
      ) : (
        <Grid container spacing={2}>
          {filtered.map((app: any) => {
            const tierColor = TIER_COLOR[app.app_tier] ?? '#9E9E9E'
            const bgAlpha = app.max_risk_score >= 0.6 ? 0.08 : 0.03

            return (
              <Grid item xs={12} sm={6} md={4} key={app.app_id}>
                <Card
                  sx={{
                    borderLeft: `3px solid ${tierColor}`,
                    bgcolor: alpha(tierColor, bgAlpha),
                    transition: 'transform 0.15s',
                    '&:hover': { transform: 'translateY(-2px)' },
                  }}
                >
                  <CardContent>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1 }}>
                      <Box>
                        <Typography variant="subtitle2" sx={{ fontWeight: 700 }}>
                          {app.app_name}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {app.business_unit}
                        </Typography>
                      </Box>
                      <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 0.4 }}>
                        <Chip label={app.app_tier?.toUpperCase()} size="small" sx={{ fontSize: '0.62rem', height: 18, bgcolor: alpha(tierColor, 0.2), color: tierColor }} />
                        {app.sev1_count > 0 && (
                          <Chip label={`${app.sev1_count} Sev1`} size="small" color="error" sx={{ height: 18, fontSize: '0.62rem' }} />
                        )}
                      </Box>
                    </Box>

                    <Box sx={{ mb: 1 }}>
                      <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.4 }}>
                        Max Risk Score
                      </Typography>
                      <RiskCell score={app.max_risk_score ?? 0} />
                    </Box>

                    <Grid container spacing={1}>
                      <Grid item xs={6}>
                        <Typography variant="caption" color="text.secondary">Op Maturity</Typography>
                        <MaturityBar value={app.operational_maturity ?? 0} />
                        <Typography variant="caption" sx={{ fontWeight: 600 }}>
                          {MATURITY_LABEL[app.operational_maturity] ?? '—'}
                        </Typography>
                      </Grid>
                      <Grid item xs={6}>
                        <Typography variant="caption" color="text.secondary">Observability</Typography>
                        <MaturityBar value={app.observability_score ?? 0} />
                      </Grid>
                    </Grid>

                    <Box sx={{ mt: 1, display: 'flex', gap: 1 }}>
                      <Tooltip title="Total incidents">
                        <Chip
                          label={`${app.incident_count} incidents`}
                          size="small"
                          variant="outlined"
                          sx={{ fontSize: '0.68rem', height: 20 }}
                        />
                      </Tooltip>
                      <Tooltip title="App criticality">
                        <Chip
                          label={`Crit ${app.criticality}/5`}
                          size="small"
                          variant="outlined"
                          sx={{ fontSize: '0.68rem', height: 20 }}
                        />
                      </Tooltip>
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
            )
          })}
        </Grid>
      )}
    </Box>
  )
}
