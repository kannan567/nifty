# Nifty Signal Dashboard

Standalone project (separate from AppLauncher) that aggregates pre-market and intraday signals to estimate **today's Nifty bias** (bullish / bearish / neutral).

**Location:** `~/Documents/nifty-dashboard`

## What it shows

- **Today's Nifty prediction** — Strong Up / Mild Up / Sideways / Mild Down / Strong Down with expected % move and close
- **Support & resistance** — from max put/call OI and prev day range
- **20+ weighted signals** across all aspects (see below)
- **Category breakdown chart** — Pre-Market, Global, Macro, Volatility, Options, Flows, Technical, Sector
- **Action plan** — practical bias-based guidance
- **Country-wise FPI flow chart** — investment (buy) vs exit (sell) by country into Indian markets
- **Nifty intraday chart** — 15-minute candles
- **Global markets** — S&P, Nasdaq, Dow, Nikkei, Hang Seng, USD/INR, crude, gold, US 10Y
- **Options snapshot** — PCR, max pain, OI walls, FII/DII flows
- **All-aspects checklist** — which data sources loaded successfully

### Signals used in prediction

| Category | Signals |
|----------|---------|
| Pre-Market | GIFT Nifty implied gap |
| Global | S&P 500, Nasdaq, Dow, Nikkei, Hang Seng, global composite |
| Macro | USD/INR, crude oil, gold, US 10Y yield |
| Volatility | India VIX level & change |
| Options | PCR, max pain, max call/put OI walls |
| Flows | FII & DII net flows (previous session) |
| Technical | Intraday momentum, price vs prev day high/low |
| Sector | Bank Nifty change |

> **Disclaimer:** Educational tool only. Uses delayed/public data. Not investment advice.

## Structure

```
nifty-dashboard/
├── api/          # Flask API — data fetch + prediction engine
└── ui/           # React + Vite + Recharts dashboard
```

## Quick start

### 1. API (port 5050)

```bash
cd ~/Documents/nifty-dashboard/api
python3 -m venv .venv          # only needed once (recreate if venv breaks after moving the folder)
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

### 2. UI (port 3100)

```bash
cd nifty-dashboard/ui
npm install
npm start
```

Open http://localhost:3100 — Vite proxies `/api` to the Flask backend.

### Tests

```bash
cd nifty-dashboard/api
source .venv/bin/activate
pytest services/prediction_test.py -v
```

## Data sources

| Signal | Source |
|--------|--------|
| Nifty, VIX, globals | Yahoo Finance (`yfinance`) |
| Option chain, PCR, OI | NSE public API (may block without session) |
| GIFT gap proxy | NSE underlying vs previous close, or Nifty day change |

When NSE blocks automated requests, options data may be empty; the dashboard still runs with available signals.

## Prediction model

Each signal maps to a score between **-1** and **+1**, multiplied by a weight. The composite score drives:

- **BULLISH** if score ≥ 0.25  
- **BEARISH** if score ≤ -0.25  
- **NEUTRAL** otherwise  

Confidence scales with the magnitude of the composite score.

## Environment

| Variable | Default | Purpose |
|----------|---------|---------|
| `VITE_API_BASE_URL` | `""` (use Vite proxy) | API base URL in production builds |

For production, build the UI with `VITE_API_BASE_URL=https://your-api-host` and deploy API + static UI separately.
