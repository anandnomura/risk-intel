import { useState } from 'react'
import {
  Box, Typography, Grid, Card, CardContent, Alert, Skeleton,
  List, ListItem, ListItemText, Divider, CircularProgress,
  Chip, LinearProgress, Button, Stack, Paper,
} from '@mui/material'
import RefreshIcon from '@mui/icons-material/Refresh'
import QuestionAnswerIcon from '@mui/icons-material/QuestionAnswer'
import { useChanges, usePrediction, useSHAP } from '../hooks/useApi'
import RiskBadge from '../components/RiskBadge'
import SHAPChart from '../components/SHAPChart'

const RCA_LABELS: Record<string, string> = {
  NO_INCIDENT: 'No Incident Expected',
  CONFIGURATION_ERROR: 'Configuration Error',
  TESTING_GAP: 'Testing Gap',
  INFRA_FAILURE: 'Infrastructure Failure',
  VENDOR_DEPENDENCY: 'Vendor Dependency',
  MONITORING_GAP: 'Monitoring Gap',
  DB_SCHEMA_ISSUE: 'DB Schema Issue',
  ROLLBACK_FAILURE: 'Rollback Failure',
  CAPACITY_ISSUE: 'Capacity Issue',
}

function PredictionPanel({ changeId }: { changeId: string }) {
  const { data: pred, isLoading } = usePrediction(changeId)
  const { data: shap } = useSHAP(changeId)

  if (isLoading) return <Box sx={{ p: 2 }}><CircularProgress size={24} /></Box>
  if (!pred) return <Alert severity="warning">No prediction available</Alert>

  return (
    <Grid container spacing={2}>
      {/* Risk Summary */}
      <Grid item xs={12} md={4}>
        <Card sx={{ bgcolor: 'background.default', height: '100%' }}>
          <CardContent>
            <Typography variant="overline" color="text.secondary">Risk Score</Typography>
            <Box sx={{ my: 1 }}>
              <Typography variant="h3" sx={{ fontWeight: 800, color: pred.predicted_risk_category === 'HIGH' ? 'error.main' : pred.predicted_risk_category === 'MEDIUM' ? 'warning.main' : 'success.main' }}>
                {(pred.predicted_risk_score * 100).toFixed(0)}
              </Typography>
              <Typography variant="caption" color="text.secondary">/ 100 risk index</Typography>
            </Box>
            <RiskBadge category={pred.predicted_risk_category} size="medium" />

            <Divider sx={{ my: 2 }} />

            <Typography variant="overline" color="text.secondary">Incident Probability</Typography>
            <LinearProgress
              variant="determinate"
              value={pred.predicted_incident_probability * 100}
              color={pred.predicted_incident_probability > 0.5 ? 'error' : pred.predicted_incident_probability > 0.25 ? 'warning' : 'success'}
              sx={{ height: 8, borderRadius: 4, my: 1 }}
            />
            <Typography variant="body2" sx={{ fontWeight: 700 }}>
              {(pred.predicted_incident_probability * 100).toFixed(1)}%
            </Typography>

            <Divider sx={{ my: 2 }} />

            <Typography variant="overline" color="text.secondary">Predicted RCA</Typography>
            <Typography variant="body1" sx={{ fontWeight: 600, mt: 0.5 }}>
              {RCA_LABELS[pred.predicted_rca_category] ?? pred.predicted_rca_category}
            </Typography>

            <Divider sx={{ my: 2 }} />

            <Typography variant="overline" color="text.secondary">ML Confidence</Typography>
            <Typography variant="body2" sx={{ fontWeight: 600, mt: 0.5 }}>
              {(pred.ml_confidence * 100).toFixed(1)}%
            </Typography>
          </CardContent>
        </Card>
      </Grid>

      {/* SHAP Explainability */}
      <Grid item xs={12} md={4}>
        <Card sx={{ bgcolor: 'background.default', height: '100%' }}>
          <CardContent>
            <Typography variant="overline" color="text.secondary">SHAP Risk Factors</Typography>
            <Box sx={{ mt: 1.5 }}>
              {pred.shap_factors?.length > 0
                ? <SHAPChart factors={pred.shap_factors} maxItems={8} />
                : <Typography variant="body2" color="text.secondary">No SHAP data available</Typography>
              }
            </Box>
          </CardContent>
        </Card>
      </Grid>

      {/* CAB Questions */}
      <Grid item xs={12} md={4}>
        <Card sx={{ bgcolor: 'background.default', height: '100%' }}>
          <CardContent>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1.5 }}>
              <QuestionAnswerIcon color="primary" />
              <Typography variant="overline" color="text.secondary">CAB Intelligence Questions</Typography>
            </Box>
            {pred.cab_questions?.length > 0 ? (
              <List dense disablePadding>
                {pred.cab_questions.map((q: string, i: number) => (
                  <ListItem key={i} alignItems="flex-start" disablePadding sx={{ mb: 1.5 }}>
                    <ListItemText
                      primary={
                        <Box sx={{ display: 'flex', gap: 1 }}>
                          <Chip label={`Q${i + 1}`} size="small" color="primary" sx={{ minWidth: 32, height: 20, fontSize: '0.65rem' }} />
                          <Typography variant="body2" sx={{ lineHeight: 1.5 }}>{q}</Typography>
                        </Box>
                      }
                    />
                  </ListItem>
                ))}
              </List>
            ) : (
              <Typography variant="body2" color="text.secondary">No critical questions identified for this change.</Typography>
            )}
          </CardContent>
        </Card>
      </Grid>
    </Grid>
  )
}

export default function CABConsole() {
  const { data: changes, isLoading, refetch } = useChanges({ limit: 20 })
  const [selectedId, setSelectedId] = useState<string | null>(null)

  const highRiskChanges = (changes ?? []).filter((c: any) => c.predicted_risk_category === 'HIGH')
  const allChanges = changes ?? []

  return (
    <Box>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3 }}>
        <Typography variant="h5">
          CAB Intelligence Console
          <Typography component="span" variant="body2" color="text.secondary" sx={{ ml: 1.5 }}>
            AI-augmented change advisory
          </Typography>
        </Typography>
        <Button size="small" startIcon={<RefreshIcon />} onClick={() => refetch()} variant="outlined">
          Refresh
        </Button>
      </Box>

      <Grid container spacing={2}>
        {/* Change Queue */}
        <Grid item xs={12} md={4}>
          <Card sx={{ height: 600, overflow: 'auto' }}>
            <CardContent>
              <Typography variant="subtitle1" gutterBottom>
                Change Queue
                <Chip label={`${allChanges.length}`} size="small" sx={{ ml: 1 }} />
                {highRiskChanges.length > 0 && (
                  <Chip label={`${highRiskChanges.length} HIGH`} size="small" color="error" sx={{ ml: 0.5 }} />
                )}
              </Typography>
              {isLoading ? (
                Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} variant="rectangular" height={60} sx={{ mb: 1, borderRadius: 1 }} />)
              ) : (
                allChanges.map((c: any) => (
                  <Paper
                    key={c.change_id}
                    onClick={() => setSelectedId(c.change_id)}
                    elevation={0}
                    sx={{
                      p: 1.5, mb: 1, cursor: 'pointer', borderRadius: 2,
                      border: '1px solid',
                      borderColor: selectedId === c.change_id ? 'primary.main' : 'divider',
                      bgcolor: selectedId === c.change_id ? 'action.selected' : 'background.default',
                      '&:hover': { bgcolor: 'action.hover' },
                    }}
                  >
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                      <Typography variant="caption" sx={{ fontWeight: 700, fontFamily: 'monospace' }}>
                        {c.change_id}
                      </Typography>
                      <RiskBadge category={c.predicted_risk_category ?? 'UNKNOWN'} />
                    </Box>
                    <Typography variant="body2" sx={{ mt: 0.3, fontSize: '0.78rem' }} noWrap>
                      {c.short_description}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {c.deployment_window} · {c.type}
                    </Typography>
                  </Paper>
                ))
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* Prediction Detail */}
        <Grid item xs={12} md={8}>
          {selectedId ? (
            <Box>
              <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 1.5 }}>
                Analysis for <strong>{selectedId}</strong>
              </Typography>
              <PredictionPanel changeId={selectedId} />
            </Box>
          ) : (
            <Card sx={{ height: 600, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Stack alignItems="center" spacing={1}>
                <QuestionAnswerIcon sx={{ fontSize: 48, color: 'text.disabled' }} />
                <Typography color="text.secondary">Select a change ticket to view AI analysis</Typography>
              </Stack>
            </Card>
          )}
        </Grid>
      </Grid>
    </Box>
  )
}
