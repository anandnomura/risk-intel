import { Box, Typography, LinearProgress, Tooltip, useTheme } from '@mui/material'

interface SHAPFactor {
  feature: string
  shap_value: number
  feature_value: number
}

interface Props {
  factors: SHAPFactor[]
  maxItems?: number
}

const FEATURE_LABELS: Record<string, string> = {
  criticality: 'App Criticality',
  operational_maturity: 'Operational Maturity',
  observability_score: 'Observability Score',
  support_maturity: 'Support Maturity',
  deployment_frequency: 'Deployment Frequency',
  vendor_dependency_score: 'Vendor Dependency Score',
  shared_infrastructure: 'Shared Infrastructure',
  emergency_change: 'Emergency Change',
  infra_change: 'Infra Change',
  db_change: 'DB Change',
  schema_change: 'Schema Change',
  vendor_dependency: 'Vendor Dependency',
  release_size: 'Release Size',
  test_coverage_score: 'Test Coverage',
  observability_ready: 'Observability Ready',
  deployment_window_risk: 'Deployment Window Risk',
  prior_incident_count: 'Prior Incident Count',
  prior_avg_mttr: 'Prior Avg MTTR (min)',
}

export default function SHAPChart({ factors, maxItems = 10 }: Props) {
  const theme = useTheme()
  const displayed = [...factors]
    .sort((a, b) => Math.abs(b.shap_value) - Math.abs(a.shap_value))
    .slice(0, maxItems)

  if (!displayed.length) return null

  const maxAbs = Math.max(...displayed.map(f => Math.abs(f.shap_value)), 0.001)

  return (
    <Box>
      {displayed.map(f => {
        const pct = Math.abs(f.shap_value) / maxAbs
        const isPositive = f.shap_value >= 0
        const barColor = isPositive
          ? theme.palette.error.main
          : theme.palette.success.main

        return (
          <Tooltip
            key={f.feature}
            title={`SHAP: ${f.shap_value > 0 ? '+' : ''}${f.shap_value.toFixed(4)} | Value: ${f.feature_value}`}
            placement="right"
          >
            <Box sx={{ mb: 1.5 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.3 }}>
                <Typography variant="caption" sx={{ fontWeight: 600 }}>
                  {FEATURE_LABELS[f.feature] ?? f.feature}
                </Typography>
                <Typography variant="caption" sx={{ color: barColor, fontWeight: 700 }}>
                  {f.shap_value > 0 ? '+' : ''}{f.shap_value.toFixed(3)}
                </Typography>
              </Box>
              <LinearProgress
                variant="determinate"
                value={pct * 100}
                sx={{
                  height: 7,
                  borderRadius: 4,
                  bgcolor: 'action.hover',
                  '& .MuiLinearProgress-bar': { bgcolor: barColor, borderRadius: 4 },
                }}
              />
            </Box>
          </Tooltip>
        )
      })}
    </Box>
  )
}
