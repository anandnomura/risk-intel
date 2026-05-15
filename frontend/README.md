# Frontend — Release Risk Intelligence Platform

## Quick Start

```bash
npm install
npm run dev
# Runs at http://localhost:5173
```

Ensure the backend is running at `http://localhost:8000` (proxied via Vite).

---

## Build for Production

```bash
npm run build
# Output: dist/
```

---

## Environment Variables

Create a `.env.local` file if needed:

```bash
VITE_API_URL=http://localhost:8000/api
```

By default the Vite dev server proxies `/api` to `http://localhost:8000`.

---

## Pages

| Route | Page | Description |
|---|---|---|
| `/dashboard` | Executive Overview | KPI metrics, risk + incident trends |
| `/cab` | CAB Intelligence Console | Change queue with AI risk analysis |
| `/correlation` | Incident Correlation | Prediction accuracy and RCA outcomes |
| `/explainability` | ML Explainability | Feature importance, training history |
| `/heatmap` | Risk Heatmap | Portfolio risk posture map |

---

## Tech Stack

| Library | Purpose |
|---|---|
| React 18 + TypeScript | UI framework |
| Vite 5 | Build tool |
| Material UI v5 | Component library (dark/light) |
| Recharts | Charts (area, bar, line, pie, radar) |
| React Router v6 | Client-side routing |
| TanStack React Query v5 | Server state management + auto-refresh |
| Zustand | Client state (simulation status, UI) |
| Axios | HTTP client |

---

## Auto-Refresh

All dashboard data refreshes automatically:
- Executive metrics: every 15s
- Changes and incidents: every 20s
- Simulation status: every 10s
- ML metrics: every 60s

---

## Theme

Supports dark and light mode. Toggle via the icon in the top-right AppBar. Default is dark mode (enterprise-grade).
