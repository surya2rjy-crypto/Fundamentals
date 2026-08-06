# NiveshLens — Indian Fundamentals Screener

Professional screening desk for **NSE equities**, organised by capital purpose:

| Mandate | Horizon | Intent |
| --- | --- | --- |
| **Buy & Hold Compounders** | 3–5+ years | Durable quality, conservative leverage, fair valuation |
| **Multibagger Contenders** | Asymmetric multi-year | Growth + efficiency with market-cap runway |
| **Swing Candidates** | Under 12 months | Liquid strength with a tactical pullback window |

This is a research aid with transparent scoring — **not investment advice**.

---

## Windows laptop users

Follow the full guide: **[docs/WINDOWS_SETUP.md](docs/WINDOWS_SETUP.md)**  
(Install Python + Node → start backend → start frontend → open browser.)

---

## Quick start

### Backend (FastAPI)

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 -m uvicorn app.main:app --app-dir . --host 0.0.0.0 --port 8000
```

API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Frontend (Vite + React)

```bash
cd frontend
npm install
npm run dev
```

UI: [http://127.0.0.1:5173](http://127.0.0.1:5173)  
Vite proxies `/api` → backend `:8000`.

---

## API examples

```bash
# List strategies
curl http://127.0.0.1:8000/api/strategies

# Run buy & hold screen
curl -X POST http://127.0.0.1:8000/api/screen \
  -H 'Content-Type: application/json' \
  -d '{"strategy":"buy_hold","limit":20,"min_score":60}'

# Multibagger
curl http://127.0.0.1:8000/api/screen/multibagger?limit=15&min_score=55

# Swing
curl http://127.0.0.1:8000/api/screen/swing?limit=15&min_score=55
```

---

## Project layout

```
backend/app/     Scoring engine, NSE universe, Yahoo Finance fetcher, API
frontend/src/    NiveshLens research UI
docs/METHODOLOGY.md   Full criteria & score weights
```

## Data notes

- Universe: curated liquid NSE names (large / mid / quality growth).
- Fundamentals via Yahoo Finance (`SYMBOL.NS`); cached ~45 minutes in-process.
- Missing fields are scored neutrally — the engine does not fabricate ROE/FCF.
- Banks & NBFCs use neutral leverage treatment.

See [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for the professional framework.
