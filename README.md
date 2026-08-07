# Q10 Multibagger Desk — Individual + Combination Screener

Live Indian equity screener for your research mandate. **Reference stock lists are not the output.**

Each run pulls fresh public data and builds:

1. **Individual lists** — one list per criterion  
2. **Combination list** — stocks that pass **all** selected criteria (AND)

## Mandate criteria

| List | Gate |
| --- | --- |
| Good–Excellent Results | Revenue / PAT YoY + results grade (Screener.in) |
| FII & DII | FII ≥5% **or** rising; DII ≥5% **or** rising |
| Promoter >55% | Promoter holding ≥55% |
| Macro / Policy | Defence, power, EMS, specialty chem themes |
| Con-call Outlook | Constructive growth proxy from live results |
| Governance | Not on denylist + balance-sheet comfort |
| Runway | Plausible 2–5Y compound profile |
| **Combination** | AND of the above |

## Run

```bash
bash scripts/start-backend.sh   # :8000
bash scripts/start-frontend.sh  # :5173
```

Open **Lists** in the UI (`/lists`) for individual + combination tabs.

```bash
# CLI — full combination
source backend/.venv/bin/activate
python scripts/screen.py --min-score 7 --limit 20

# CLI — every individual list + combination summary
python scripts/screen.py --lists --limit 15

# One individual criterion
python scripts/screen.py --criterion results --limit 20
python scripts/screen.py --criterion fii_dii
python scripts/screen.py --criterion promoter
```

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /api/criteria` | Catalog of individual screens |
| `GET /api/screen/individual/{id}` | One criterion list (`results`, `fii_dii`, `promoter`, `macro_policy`, `con_call`, `governance`, `runway`) |
| `GET /api/screen/combination` | AND combination (`?criteria=results,promoter,fii_dii`) |
| `GET /api/screen/lists` | Bundle: all individual lists + combination |
| `GET /api/screen` | Full hard-gate combination (legacy) |
| `GET /api/export.csv?mode=combination` | CSV export (`mode=individual:results` also works) |

## Notes

- Universe ≈ 120 NSE names across policy themes + liquid compounders (input set only).
- Educational research aid — **not investment advice**. Verify NSE/BSE filings.
- Conference-call quality is proxied from results until transcript NLP is added.
- Governance denylist starts empty — continuous manual monitoring of promoters is still required.
- Screener.in / Yahoo can lag or omit fields; missing critical fields → gate `unknown` / fail under strict mode.

Windows users: see [docs/WINDOWS_SETUP.md](docs/WINDOWS_SETUP.md).  
Methodology: [docs/METHODOLOGY.md](docs/METHODOLOGY.md).
