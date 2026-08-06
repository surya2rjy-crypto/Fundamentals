# Q10 Multibagger Desk — Live Screener

Dynamic Indian equity screener. **Reference stock lists are not the output.**

Each run pulls fresh public data and applies your hard gates. When shareholding or quarterly results change, the ranked list changes.

## Hard gates (live)

| Gate | Live source |
| --- | --- |
| Revenue / PAT growth | Screener.in quarterly tables (YoY) |
| Promoter ≥ 55% | Screener.in shareholding |
| FII ≥ 5% or QoQ ↑ | Screener.in shareholding |
| DII QoQ ↑ | Screener.in shareholding |
| Policy theme | Universe theme tag (defence / power / EMS / specialty chem) |
| Balance sheet | Yahoo Finance D/E + FCF |
| Governance | Maintained denylist (start empty) + manual monitoring note |
| Outlook | Proxy from live results trajectory (not transcript NLP yet) |
| Compound runway | Market cap + growth |

## Run

```bash
bash scripts/start-backend.sh   # :8000
bash scripts/start-frontend.sh  # :5173
```

```bash
# CLI live screen
source backend/.venv/bin/activate
python scripts/screen.py --min-score 7 --limit 20
python scripts/screen.py --refresh --csv /tmp/q10.csv
```

## API

- `GET /api/screen?min_score=7&min_promoter=55&min_fii=5&require_all_hard_gates=true&refresh=false`
- `GET /api/stocks/{SYMBOL}`
- `GET /api/export.csv`

## Notes

- Universe ≈ 120 NSE names across policy themes + liquid compounders (input set only).
- Educational research aid — not investment advice. Verify NSE/BSE filings.
- Screener.in / Yahoo can lag or omit fields; missing critical fields → gate `unknown` / fail under strict mode.
