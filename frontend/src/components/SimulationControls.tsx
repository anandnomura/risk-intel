import { Box, Button, CircularProgress, Tooltip } from '@mui/material'
import PlayArrowIcon from '@mui/icons-material/PlayArrow'
import PauseIcon from '@mui/icons-material/Pause'
import AddIcon from '@mui/icons-material/Add'
import { useSimulationStatus, useStartSimulation, useStopSimulation, useGenerateChange } from '../hooks/useApi'

export default function SimulationControls() {
  const { data: status } = useSimulationStatus()
  const startSim = useStartSimulation()
  const stopSim = useStopSimulation()
  const genChange = useGenerateChange()

  const isRunning = status?.running ?? true

  return (
    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
      <Tooltip title="Generate change ticket now">
        <Button
          size="small"
          variant="outlined"
          startIcon={genChange.isPending ? <CircularProgress size={12} /> : <AddIcon />}
          onClick={() => genChange.mutate(undefined)}
          disabled={genChange.isPending}
          sx={{ fontSize: '0.75rem', py: 0.4 }}
        >
          Generate
        </Button>
      </Tooltip>

      <Tooltip title={isRunning ? 'Pause simulation' : 'Start simulation'}>
        <Button
          size="small"
          variant="outlined"
          color={isRunning ? 'warning' : 'success'}
          startIcon={isRunning ? <PauseIcon /> : <PlayArrowIcon />}
          onClick={() => isRunning ? stopSim.mutate() : startSim.mutate()}
          sx={{ fontSize: '0.75rem', py: 0.4 }}
        >
          {isRunning ? 'Pause' : 'Resume'}
        </Button>
      </Tooltip>
    </Box>
  )
}
