import { createTheme, PaletteMode } from '@mui/material'

const getDesignTokens = (mode: PaletteMode) => ({
  palette: {
    mode,
    ...(mode === 'dark'
      ? {
          primary: { main: '#4FC3F7', light: '#81D4FA', dark: '#0288D1' },
          secondary: { main: '#CE93D8', light: '#F3E5F5', dark: '#7B1FA2' },
          background: { default: '#0A0E1A', paper: '#111827' },
          error: { main: '#EF5350' },
          warning: { main: '#FFA726' },
          success: { main: '#66BB6A' },
          info: { main: '#29B6F6' },
          text: { primary: '#E8EAED', secondary: '#9AA0A6' },
          divider: 'rgba(255,255,255,0.08)',
        }
      : {
          primary: { main: '#1565C0', light: '#42A5F5', dark: '#0D47A1' },
          secondary: { main: '#7B1FA2', light: '#CE93D8', dark: '#4A148C' },
          background: { default: '#F0F4F8', paper: '#FFFFFF' },
          error: { main: '#D32F2F' },
          warning: { main: '#F57C00' },
          success: { main: '#388E3C' },
          info: { main: '#0288D1' },
        }),
  },
  typography: {
    fontFamily: '"Inter", "Roboto", "Helvetica Neue", sans-serif',
    h4: { fontWeight: 700 },
    h5: { fontWeight: 700 },
    h6: { fontWeight: 600 },
    subtitle1: { fontWeight: 500 },
    body2: { fontSize: '0.813rem' },
  },
  shape: { borderRadius: 10 },
  components: {
    MuiCard: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          border: mode === 'dark' ? '1px solid rgba(255,255,255,0.06)' : '1px solid rgba(0,0,0,0.06)',
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: { fontWeight: 600, fontSize: '0.75rem' },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: { textTransform: 'none', fontWeight: 600 },
      },
    },
    MuiTableCell: {
      styleOverrides: {
        head: { fontWeight: 700, fontSize: '0.75rem', letterSpacing: '0.05em', textTransform: 'uppercase' },
      },
    },
  },
})

export const createAppTheme = (mode: PaletteMode) =>
  createTheme(getDesignTokens(mode))
