import { useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import {
  Box, Drawer, AppBar, Toolbar, Typography, List, ListItem,
  ListItemButton, ListItemIcon, ListItemText, IconButton, Tooltip,
  Chip, Divider, useTheme, alpha,
} from '@mui/material'
import DashboardIcon from '@mui/icons-material/Dashboard'
import PolicyIcon from '@mui/icons-material/Policy'
import BugReportIcon from '@mui/icons-material/BugReport'
import PsychologyIcon from '@mui/icons-material/Psychology'
import MapIcon from '@mui/icons-material/Map'
import LightModeIcon from '@mui/icons-material/LightMode'
import DarkModeIcon from '@mui/icons-material/DarkMode'
import MenuIcon from '@mui/icons-material/Menu'
import ChevronLeftIcon from '@mui/icons-material/ChevronLeft'
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome'
import SimulationControls from '../components/SimulationControls'

const DRAWER_WIDTH = 240

const NAV_ITEMS = [
  { path: '/dashboard', label: 'Executive Overview', icon: <DashboardIcon /> },
  { path: '/cab', label: 'CAB Intelligence', icon: <PolicyIcon /> },
  { path: '/correlation', label: 'Incident Correlation', icon: <BugReportIcon /> },
  { path: '/explainability', label: 'ML Explainability', icon: <PsychologyIcon /> },
  { path: '/heatmap', label: 'Risk Heatmap', icon: <MapIcon /> },
]

interface Props {
  children: React.ReactNode
  onToggleTheme: () => void
  mode: 'dark' | 'light'
}

export default function MainLayout({ children, onToggleTheme, mode }: Props) {
  const [open, setOpen] = useState(true)
  const navigate = useNavigate()
  const location = useLocation()
  const theme = useTheme()

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      {/* AppBar */}
      <AppBar
        position="fixed"
        elevation={0}
        sx={{
          zIndex: theme.zIndex.drawer + 1,
          bgcolor: theme.palette.background.paper,
          borderBottom: `1px solid ${theme.palette.divider}`,
          color: theme.palette.text.primary,
        }}
      >
        <Toolbar sx={{ gap: 1 }}>
          <IconButton edge="start" onClick={() => setOpen(o => !o)} size="small">
            {open ? <ChevronLeftIcon /> : <MenuIcon />}
          </IconButton>

          <AutoAwesomeIcon sx={{ color: 'primary.main', ml: 1 }} />
          <Typography variant="h6" noWrap sx={{ flexGrow: 1, ml: 0.5, fontWeight: 700, letterSpacing: '-0.02em' }}>
            Release Risk Intelligence
          </Typography>

          <Chip
            label="LIVE"
            size="small"
            color="success"
            sx={{ fontWeight: 700, fontSize: '0.65rem', height: 20, animation: 'pulse 2s infinite' }}
          />

          <SimulationControls />

          <Tooltip title={`Switch to ${mode === 'dark' ? 'light' : 'dark'} mode`}>
            <IconButton onClick={onToggleTheme} size="small" sx={{ ml: 1 }}>
              {mode === 'dark' ? <LightModeIcon fontSize="small" /> : <DarkModeIcon fontSize="small" />}
            </IconButton>
          </Tooltip>
        </Toolbar>
      </AppBar>

      {/* Sidebar */}
      <Drawer
        variant="permanent"
        open={open}
        sx={{
          width: open ? DRAWER_WIDTH : 64,
          flexShrink: 0,
          transition: theme.transitions.create('width'),
          '& .MuiDrawer-paper': {
            width: open ? DRAWER_WIDTH : 64,
            overflow: 'hidden',
            transition: theme.transitions.create('width'),
            bgcolor: theme.palette.background.paper,
            borderRight: `1px solid ${theme.palette.divider}`,
            top: 64,
          },
        }}
      >
        <Box sx={{ mt: 1 }}>
          <List dense>
            {NAV_ITEMS.map(item => {
              const active = location.pathname === item.path
              return (
                <ListItem key={item.path} disablePadding sx={{ display: 'block', mb: 0.5, px: 1 }}>
                  <ListItemButton
                    onClick={() => navigate(item.path)}
                    sx={{
                      borderRadius: 2,
                      bgcolor: active ? alpha(theme.palette.primary.main, 0.12) : 'transparent',
                      color: active ? 'primary.main' : 'text.secondary',
                      '&:hover': { bgcolor: alpha(theme.palette.primary.main, 0.08) },
                      minHeight: 44,
                    }}
                  >
                    <ListItemIcon sx={{ minWidth: 36, color: 'inherit' }}>{item.icon}</ListItemIcon>
                    {open && (
                      <ListItemText
                        primary={item.label}
                        primaryTypographyProps={{ fontSize: '0.82rem', fontWeight: active ? 700 : 500 }}
                      />
                    )}
                  </ListItemButton>
                </ListItem>
              )
            })}
          </List>
          <Divider sx={{ mx: 1, my: 2 }} />
          {open && (
            <Box sx={{ px: 2 }}>
              <Typography variant="caption" color="text.disabled" sx={{ fontWeight: 600, letterSpacing: '0.06em' }}>
                ENTERPRISE SIMULATION
              </Typography>
              <Typography variant="caption" display="block" color="text.disabled" sx={{ mt: 0.5 }}>
                25 Apps · Live ML Scoring
              </Typography>
            </Box>
          )}
        </Box>
      </Drawer>

      {/* Main content */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          p: 3,
          mt: 8,
          ml: 0,
          bgcolor: theme.palette.background.default,
          minHeight: '100vh',
        }}
      >
        {children}
      </Box>

      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }
      `}</style>
    </Box>
  )
}
