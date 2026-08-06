# NiveshLens — Indian Stock Selection Framework

Institutional-style research desk for **NSE equities**.

**Do not start with individual stocks.** Follow:

**Macro → Government Policies → Sector → Industry → Company Fundamentals → Valuation → Technical Entry**

Most investors reverse this and buy good companies in weak sectors.

---

## Mandates

| Mandate | Horizon | Intent |
| --- | --- | --- |
| **Buy & Hold** | 1–2 years | Fundamentally strong names in policy-supported sectors |
| **Multibagger** | 1–2 years asymmetric | Small/mid growth + ROCE + capacity/order-book runway |
| **Swing** | Under 12 months | Quarterly momentum + constructive technicals |

This is a transparent research aid — **not investment advice**.

---

## What's inside

- Research-backed **Tier-1 / Tier-2 / Tier-3** sectors for FY26–FY28 with Budget 2026-27 / PIB validations
- Government policy map (PLI, defence indigenisation, ISM 2.0, ECMS, data-centre tax holiday, public capex, RE)
- **100-point institutional scorecard** (sector 15 · govt 10 · growth · ROE · cash · debt · management · valuation · technical)
- **3-stage pipeline**: universe → ~100 → ~20 → ~5 high conviction
- Live screener + stock detail pages + CSV export

---

## Quick start

### Backend (FastAPI)

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 -m uvicorn app.main:app --app-dir . --host 0.0.0.0 --port 8000
```

API docs: http://127.0.0.1:8000/docs

### Frontend (Vite + React)

```bash
cd frontend
npm install
npm run dev
```

UI: http://127.0.0.1:5173  
Vite proxies `/api` → backend `:8000`.

**Windows:** see [docs/WINDOWS_SETUP.md](docs/WINDOWS_SETUP.md)

---

## Key API routes

| Route | Purpose |
| --- | --- |
| `GET /api/framework` | Macro thesis, policies, pipeline, scorecard, checklists |
| `GET /api/sectors` | Tiered booming sectors with validations |
| `POST /api/screen` | Run mandate screener |
| `GET /api/pipeline/{strategy}` | 3-stage narrowing |
| `GET /api/stock/{symbol}` | Full scorecard for one name |
| `GET /api/screen/{strategy}/csv` | CSV export |

---

## Research notes (Aug 2026)

Tier-1 conviction is concentrated where **policy + corporate capex** intersect:

- Defence (MoD ₹7.85 lakh Cr; capital acquisition ~₹1.85 lakh Cr)
- Electronics / EMS (ECMS outlay ₹40,000 Cr; ISM 2.0)
- Data centres (tax holiday till 2047 for eligible cloud via Indian DCs)
- Power equipment & renewables (electricity share of private capex rising)
- Railways & capital goods (public capex ₹12.2 lakh Cr)

Sources: Union Budget 2026-27 / PIB, MoD budget notes, MOSPI private capex survey commentary, KPMG Decoding Indian Economy FY2026, Equirus / FE power investment estimates.

See [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for full criteria.
