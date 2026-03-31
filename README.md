# NSE/BSE Stock Insights Platform

Assignment-ready full stack project using **bhavcopy CSV ingestion**, **FastAPI backend**, and **React dashboard**.

## What is included

- Top 10 Indian companies pre-configured:
  - RELIANCE, TCS, HDFCBANK, INFY, ICICIBANK, HINDUNILVR, ITC, SBIN, BHARTIARTL, LT
- Data pipeline with Pandas:
  - missing value handling
  - date format normalization
  - numeric type correction
- Required metrics:
  - Daily Return = (CLOSE - OPEN) / OPEN
  - 7-day Moving Average
  - 52-week High/Low
- Custom creative metric:
  - Volatility-aware Sentiment Index
- REST APIs with Swagger docs (`/docs`)
- React dashboard:
  - single stock and compare mode
  - 30/90/180 day filters
  - top gainers and losers insights

---

## Project structure

```text
nse-bse_app/
  backend/
    app/
      main.py
      config.py
      data_loader.py
      metrics.py
    data/bhavcopy/
      sample_bhavcopy.csv
    scripts/
      generate_sample_bhavcopy.py
    requirements.txt
  frontend/
    src/
      App.jsx
      api.js
      styles.css
      components/StockChart.jsx
    package.json
```

---

## Run backend (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

- API docs: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

## Run frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Open:

- `http://127.0.0.1:5173`

---

## Run with Docker (recommended for reviewers)

From project root:

```bash
make up
```

Open:

- Frontend dashboard: `http://localhost:5173`
- Backend Swagger docs: `http://localhost:8000/docs`

Stop containers:

```bash
make down
```

If you update CSV files in `backend/data/bhavcopy/`, rebuild:

```bash
make up
```

Useful extras:

```bash
make logs
```

---

## Bhavcopy CSV usage (important)

The backend reads all CSVs from:

- `backend/data/bhavcopy/*.csv`

Expected columns (case-insensitive mapping supported):

- `SYMBOL`, `OPEN`, `HIGH`, `LOW`, `CLOSE`, `TOTTRDQTY`, `TIMESTAMP`

You can replace the sample file with real NSE/BSE bhavcopy CSVs.

If you want to regenerate demo data:

```bash
python3 backend/scripts/generate_sample_bhavcopy.py
```

---

## API endpoints

- `GET /companies` -> all available companies
- `GET /data/{symbol}?days=30` -> latest stock rows + computed metrics
- `GET /summary/{symbol}` -> 52W high/low + average close + custom insights
- `GET /compare?symbol1=INFY&symbol2=TCS&days=90` -> stock comparison + correlation
- `GET /prediction/{symbol}?horizon=7&train_days=60` -> next-days price forecast (light ML)
- `GET /insights/top-movers?days=30` -> top gainers and top losers

---

## Creativity / value add

This project includes a custom **sentiment index**:

- `sentiment_index = momentum_7d / (1 + abs(volatility_score))`

where:

- `momentum_7d = pct_change(close, 7)`
- `volatility_score = std(daily_return over 14 days) * sqrt(252)`

This gives a risk-adjusted directional signal and is visualized in summary cards.

---

## Extra advanced analytics (dashboard upgrades)

- `52W Position` = `(close - low52) / (high52 - low52)` (0 to 1)
- `Trend Strength` = `(MA7 / MA30) - 1`
- `Volatility Level` = Low/Medium/High based on latest `volatility_score`
- Dashboard prediction toggle draws a dashed line for the next 7 business days.
