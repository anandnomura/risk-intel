import { Box, Card, CardContent, Typography, Skeleton, useTheme, alpha } from '@mui/material'
import TrendingUpIcon from '@mui/icons-material/TrendingUp'
import TrendingDownIcon from '@mui/icons-material/TrendingDown'

interface Props {
  title: string
  value: string | number
  subtitle?: string
  trend?: 'up' | 'down' | 'neutral'
  trendLabel?: string
  icon?: React.ReactNode
  color?: 'primary' | 'success' | 'warning' | 'error' | 'info'
  loading?: boolean
}

const COLOR_MAP = {
  primary: '#4FC3F7',
  success: '#66BB6A',
  warning: '#FFA726',
  error: '#EF5350',
  info: '#29B6F6',
}

export default function MetricCard({ title, value, subtitle, trend, trendLabel, icon, color = 'primary', loading }: Props) {
  const theme = useTheme()
  const hex = COLOR_MAP[color]

  return (
    <Card sx={{ height: '100%', position: 'relative', overflow: 'hidden' }}>
      <Box
        sx={{
          position: 'absolute', top: 0, right: 0,
          width: 80, height: 80, borderRadius: '0 10px 0 100%',
          bgcolor: alpha(hex, 0.12),
        }}
      />
      <CardContent sx={{ pb: '16px !important' }}>
        <Box sx={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', mb: 1 }}>
          <Typography variant="body2" color="text.secondary" sx={{ fontWeight: 600, letterSpacing: '0.04em', textTransform: 'uppercase', fontSize: '0.7rem' }}>
            {title}
          </Typography>
          {icon && (
            <Box sx={{ color: hex, opacity: 0.8 }}>{icon}</Box>
          )}
        </Box>

        {loading ? (
          <Skeleton variant="text" width="60%" height={40} />
        ) : (
          <Typography variant="h4" sx={{ fontWeight: 800, color: hex, lineHeight: 1.1 }}>
            {value}
          </Typography>
        )}

        {(subtitle || trend) && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5, mt: 0.5 }}>
            {trend === 'up' && <TrendingUpIcon sx={{ fontSize: 14, color: theme.palette.success.main }} />}
            {trend === 'down' && <TrendingDownIcon sx={{ fontSize: 14, color: theme.palette.error.main }} />}
            <Typography variant="caption" color="text.secondary">
              {trendLabel || subtitle}
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  )
}
