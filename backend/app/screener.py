"""Orchestrate live universe fetch → gates → score → ranked screen."""

from __future__ import annotations

from datetime import datetime, timezone

from .data_fetcher import fetch_one, fetch_universe
from .gates import evaluate_gates, gates_ok
from .models import ScreenRequest, ScreenResponse, ScreenedStock
from .scoring import (
    grade_for,
    multibagger_probability,
    overall_score,
    score_categories,
    why_text,
)
from .universe import UNIVERSE, universe_size

CRITERIA = [
    "Strong recent results (Revenue, EBITDA/OP, PAT from latest quarters)",
    "FII holding ≥5% or meaningful QoQ increase",
    "DII holding increasing QoQ",
    "Promoter holding ≥55% (soft-pass only if within 5pp in core policy theme)",
    "Government / macro policy theme alignment (defence, power, EMS, specialty chem)",
    "Balance sheet & cash comfort",
    "Not on governance denylist (manual monitoring still required)",
    "Constructive growth outlook proxy from live results",
    "Plausible 2–5 year compound runway",
]

DISCLAIMER = (
    "Educational live screener only — not investment advice. Shareholding and "
    "quarterly figures are pulled from public Screener.in pages; quotes/ratios from "
    "Yahoo Finance. Numbers can lag NSE/BSE filings. Conference-call quality is proxied "
    "from results until transcript NLP is added. Always verify primary filings."
)


def run_screen(request: ScreenRequest) -> ScreenResponse:
    stocks = fetch_universe(force=request.refresh)
    if request.theme:
        stocks = [s for s in stocks if s.theme == request.theme]

    results: list[ScreenedStock] = []
    passed_gate_count = 0

    for stock in stocks:
        if not stock.data_ok and stock.price is None:
            continue
        gates = evaluate_gates(
            stock,
            min_promoter=request.min_promoter,
            min_fii=request.min_fii,
            policy_themes_only=request.policy_themes_only,
        )
        ok = gates_ok(
            gates,
            require_all=request.require_all_hard_gates,
            allow_soft=request.allow_soft_pass,
        )
        if ok:
            passed_gate_count += 1
        elif request.require_all_hard_gates:
            continue

        cats = score_categories(stock, gates)
        score = overall_score(cats, gates)
        if score < request.min_score:
            continue

        fails = [g.label for g in gates if g.status.value == "fail"]
        results.append(
            ScreenedStock(
                rank=0,
                symbol=stock.symbol,
                name=stock.name,
                sector=stock.sector,
                theme=stock.theme,
                overall_score=score,
                grade=grade_for(score),
                gates_passed=sum(
                    1 for g in gates if g.status.value in {"pass", "soft_pass"}
                ),
                gates_total=len(gates),
                hard_gates=gates,
                categories=cats,
                stock=stock,
                multibagger_probability=multibagger_probability(score, gates, stock),
                why=why_text(stock, score, gates),
                fails=fails,
            )
        )

    results.sort(key=lambda r: (-r.overall_score, -r.gates_passed, r.symbol))
    limited = results[: request.limit]
    for i, row in enumerate(limited, start=1):
        row.rank = i

    return ScreenResponse(
        generated_at=datetime.now(timezone.utc).isoformat(),
        universe_size=universe_size(),
        fetched=len(stocks),
        screened=len(results),
        passed_gates=passed_gate_count,
        criteria=CRITERIA,
        results=limited,
        disclaimer=DISCLAIMER,
        data_as_of_note=(
            "Live pull from Screener.in shareholding/quarters + Yahoo Finance quotes. "
            "Re-run with refresh=true as new filings arrive — rankings will change."
        ),
    )


def detail(symbol: str, *, refresh: bool = False, min_promoter: float = 55.0, min_fii: float = 5.0):
    stock = fetch_one(symbol, force=refresh)
    if stock is None:
        return None
    gates = evaluate_gates(stock, min_promoter=min_promoter, min_fii=min_fii)
    cats = score_categories(stock, gates)
    score = overall_score(cats, gates)
    return ScreenedStock(
        rank=1,
        symbol=stock.symbol,
        name=stock.name,
        sector=stock.sector,
        theme=stock.theme,
        overall_score=score,
        grade=grade_for(score),
        gates_passed=sum(1 for g in gates if g.status.value in {"pass", "soft_pass"}),
        gates_total=len(gates),
        hard_gates=gates,
        categories=cats,
        stock=stock,
        multibagger_probability=multibagger_probability(score, gates, stock),
        why=why_text(stock, score, gates),
        fails=[g.label for g in gates if g.status.value == "fail"],
    )


def themes_payload():
    from .watchlist import THEMES  # theme blurbs only — not stock picks

    return THEMES
