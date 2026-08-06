# Q10 Multibagger Desk

Independent research desk that stress-tests Indian equities for **quality multibagger** potential — not a generic quarterly-results screener.

Built on a separate branch from earlier NiveshLens work. Do not merge those versions into this product.

## Research mandate (all required)

1. Strong Q1 FY27 results (Revenue, EBITDA, PAT, Order Book / Guidance)
2. FII holding >5% **or** meaningful increase
3. DII holding increasing
4. Promoter holding >55% (soft-pass only for exceptional quality slightly below)
5. Positive conference-call outlook
6. Government policy tailwinds
7. Strong balance sheet & cash generation
8. No major governance / promoter red flags
9. Credible 2–5 year compound opportunity

## What you get

- **57-parameter stress-test** across 11 categories
- **10 hard research gates** with pass / soft-pass / fail
- Curated high-conviction universe (defence, power, EMS, specialty chem, digital gov, export mfg)
- **Top 10 watchlist** with live Yahoo Finance enrichment (`SYMBOL.NS`)
- Theme briefs aligned to Union Budget / Make in India / PLI / PM-KUSUM style policy drivers
- CSV export + CLI

## Quick start

```bash
# Terminal 1 — API
bash scripts/start-backend.sh

# Terminal 2 — UI
bash scripts/start-frontend.sh
```

Open http://localhost:5173

### CLI

```bash
cd backend && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd ..
python scripts/screen.py --top10 --csv /tmp/q10.csv
```

## Highest conviction (desk priors)

| Company | Sector | Rating |
| --- | --- | --- |
| KEI Industries | Power Cables | ★★★★★ |
| Kaynes Technology | EMS | ★★★★★ |
| Data Patterns | Defence Electronics | ★★★★★ |
| Himadri Speciality Chemical | Battery Materials | ★★★★★ |
| Shakti Pumps | Solar & Agriculture | ★★★★★ |

See `docs/METHODOLOGY.md` and `docs/WINDOWS_SETUP.md`.

## Disclaimer

Educational research aid only — **not investment advice**. Ownership and results figures are approximate research snapshots. Always verify NSE/BSE filings and conference-call transcripts. Governance can change.
