# Q10 Live Screening Methodology

## Design principle

The earlier reference table (KEI, Kaynes, etc.) was **example criteria illustration only**.  
This build does **not** emit that list. It screens a live universe and returns whoever currently satisfies the gates.

## Pipeline

1. **Universe** — NSE symbols tagged with policy themes  
2. **Fetch** — Screener.in (promoter / FII / DII + quarterly sales & profits) + Yahoo Finance (price, mcap, PE, ROE, D/E, FCF)  
3. **Hard gates** — all mandate checks evaluated from fetched numbers  
4. **Score** — 11-category dynamic scorecard from the same live fields  
5. **Rank** — sort by score among gate-passers  

Re-run with `refresh=true` after new filings → output can change.

## Gate rules (defaults)

- Revenue YoY ≥ 15% (soft if 8%+ with Good/Strong/Excellent grade)
- PAT YoY ≥ 12% (soft if non-negative with Strong/Excellent)
- Promoter ≥ 55% (soft if within 5pp and core policy theme)
- FII ≥ 5% **or** QoQ increase ≥ 0.5pp
- DII QoQ change > 0 (soft if flat with DII ≥ 10%)
- Theme in defence / power / EMS / specialty chem when `policy_themes_only=true`
- Non-financial D/E ≤ 1.5 (prefer FCF ≥ 0)
- Not on governance denylist
- Growth outlook proxy from results grade/trajectory
- Market-cap + growth runway check

## What is still proxied

- **Conference-call language** — proxied via live results trajectory until transcript NLP is added  
- **Fraud / accounting scandals** — denylist + disclosure; always verify news/filings  

## Data limits

Public HTML/API sources can throttle, lag, or miss fields. Strict mode treats missing ownership/results as non-pass.
