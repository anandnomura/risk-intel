import { Chip } from '@mui/material'

interface Props {
  category: string
  size?: 'small' | 'medium'
}

const RISK_CONFIG: Record<string, { label: string; color: 'error' | 'warning' | 'success' | 'default' }> = {
  HIGH: { label: 'HIGH RISK', color: 'error' },
  MEDIUM: { label: 'MEDIUM RISK', color: 'warning' },
  LOW: { label: 'LOW RISK', color: 'success' },
  UNKNOWN: { label: 'UNKNOWN', color: 'default' },
}

export default function RiskBadge({ category, size = 'small' }: Props) {
  const cfg = RISK_CONFIG[category?.toUpperCase()] ?? RISK_CONFIG.UNKNOWN
  return (
    <Chip
      label={cfg.label}
      color={cfg.color}
      size={size}
      variant="filled"
    />
  )
}
