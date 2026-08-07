"""Orchestrate live universe fetch → gates → score → ranked screens.

Supports:
  - Full combination screen (all hard gates)
  - Individual criterion lists (one mandate pillar at a time)
  - Bundle response with every individual list + combination
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from .criteria_lists import (
    COMBINATION_CRITERION_IDS,
    CRITERION_BY_ID,
    CRITERION_DEFS,
    criterion_catalog,
)
from .data_fetcher import fetch_one, fetch_universe
from .gates import evaluate_gates, gates_ok, selected_gates_ok
from .models import (
    CriterionId,
    CriterionListBundle,
    ScreenRequest,
    ScreenResponse,
    ScreenedStock,
)
from .scoring import (
    grade_for,
    multibagger_probability,
    overall_score,
    score_categories,
    why_text,
)
from .universe import UNIVERSE, universe_size

CRITERIA = [
    "Strong recent results (Good / Strong / Excellent — Revenue, EBITDA/OP, PAT)",
    "FII holding ≥5% or meaningful QoQ increase",
    "DII holding ≥5% or increasing QoQ",
    "Promoter holding ≥55% (soft-pass only if within 5pp in core policy theme)",
    "Government / macro policy theme alignment (defence, power, EMS, specialty chem)",
    "Constructive future growth outlook (con-call proxy from live results)",
    "High-quality promoters / management — not on governance denylist; no major red flags",
    "Balance sheet & cash comfort",
    "Plausible 2–5 year compound runway",
]

DISCLAIMER = (
    "Educational live screener only — not investment advice. Shareholding and "
    "quarterly figures are pulled from public Screener.in pages; quotes/ratios from "
    "Yahoo Finance. Numbers can lag NSE/BSE filings. Conference-call quality is proxied "
    "from results until transcript NLP is added. Always verify primary filings and "
    "promoter/management integrity independently."
)

DATA_NOTE = (
    "Live pull from Screener.in shareholding/quarters + Yahoo Finance quotes. "
    "Re-run with refresh=true as new filings arrive — rankings will change."
)


def _build_row(
    stock,
    gates,
    *,
    score_floor: float = 0.0,
) -> Optional[ScreenedStock]:
    cats = score_categories(stock, gates)
    score = overall_score(cats, gates)
    if score < score_floor:
        return None
    fails = [g.label for g in gates if g.status.value == "fail"]
    return ScreenedStock(
        rank=0,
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
        fails=fails,
    )


def _rank(results: list[ScreenedStock], limit: int) -> list[ScreenedStock]:
    results.sort(key=lambda r: (-r.overall_score, -r.gates_passed, r.symbol))
    limited = results[:limit]
    for i, row in enumerate(limited, start=1):
        row.rank = i
    return limited


def _eval_stock(stock, request: ScreenRequest):
    return evaluate_gates(
        stock,
        min_promoter=request.min_promoter,
        min_fii=request.min_fii,
        min_dii=request.min_dii,
        policy_themes_only=request.policy_themes_only,
    )


def run_screen(request: ScreenRequest) -> ScreenResponse:
    """Combination screen — all hard gates (full mandate)."""
    stocks = fetch_universe(force=request.refresh)
    if request.theme:
        stocks = [s for s in stocks if s.theme == request.theme]

    results: list[ScreenedStock] = []
    passed_gate_count = 0

    for stock in stocks:
        if not stock.data_ok and stock.price is None:
            continue
        gates = _eval_stock(stock, request)
        ok = gates_ok(
            gates,
            require_all=request.require_all_hard_gates,
            allow_soft=request.allow_soft_pass,
        )
        if ok:
            passed_gate_count += 1
        elif request.require_all_hard_gates:
            continue

        row = _build_row(stock, gates, score_floor=request.min_score)
        if row is not None:
            results.append(row)

    limited = _rank(results, request.limit)
    now = datetime.now(timezone.utc).isoformat()
    return ScreenResponse(
        generated_at=now,
        universe_size=universe_size(),
        fetched=len(stocks),
        screened=len(results),
        passed_gates=passed_gate_count,
        criteria=CRITERIA,
        results=limited,
        disclaimer=DISCLAIMER,
        data_as_of_note=DATA_NOTE,
        mode="combination",
        active_criterion=None,
        active_criterion_title="Full combination (all hard gates)",
    )


def run_individual_criterion(
    criterion_id: CriterionId,
    request: ScreenRequest,
) -> ScreenResponse:
    """Stocks that pass a single named criterion (individual list)."""
    if criterion_id not in CRITERION_BY_ID:
        raise KeyError(criterion_id)
    cdef = CRITERION_BY_ID[criterion_id]

    stocks = fetch_universe(force=request.refresh)
    if request.theme:
        stocks = [s for s in stocks if s.theme == request.theme]

    results: list[ScreenedStock] = []
    passed = 0

    for stock in stocks:
        if not stock.data_ok and stock.price is None:
            continue
        gates = _eval_stock(stock, request)
        ok = selected_gates_ok(
            gates,
            cdef.gate_ids,
            require_all=cdef.require_all_gates,
            allow_soft=request.allow_soft_pass,
        )
        if not ok:
            continue
        passed += 1
        # Individual lists: do not apply combination score floor by default
        row = _build_row(stock, gates, score_floor=0.0)
        if row is not None and row.overall_score >= request.min_score:
            results.append(row)

    limited = _rank(results, request.limit)
    now = datetime.now(timezone.utc).isoformat()
    return ScreenResponse(
        generated_at=now,
        universe_size=universe_size(),
        fetched=len(stocks),
        screened=len(results),
        passed_gates=passed,
        criteria=[f"{cdef.title}: {cdef.description}"],
        results=limited,
        disclaimer=DISCLAIMER,
        data_as_of_note=DATA_NOTE,
        mode="individual",
        active_criterion=criterion_id,
        active_criterion_title=cdef.title,
    )


def run_combination_of(
    criterion_ids: list[CriterionId],
    request: ScreenRequest,
) -> ScreenResponse:
    """AND-combination of selected criteria (subset or full mandate)."""
    if not criterion_ids:
        criterion_ids = list(COMBINATION_CRITERION_IDS)

    defs = [CRITERION_BY_ID[c] for c in criterion_ids if c in CRITERION_BY_ID]
    gate_ids: list[str] = []
    for d in defs:
        gate_ids.extend(d.gate_ids)
    # de-dupe preserving order
    seen: set[str] = set()
    unique_gates: list[str] = []
    for gid in gate_ids:
        if gid not in seen:
            seen.add(gid)
            unique_gates.append(gid)

    stocks = fetch_universe(force=request.refresh)
    if request.theme:
        stocks = [s for s in stocks if s.theme == request.theme]

    results: list[ScreenedStock] = []
    passed = 0
    for stock in stocks:
        if not stock.data_ok and stock.price is None:
            continue
        gates = _eval_stock(stock, request)
        ok = selected_gates_ok(
            gates,
            unique_gates,
            require_all=True,
            allow_soft=request.allow_soft_pass,
        )
        if not ok:
            continue
        passed += 1
        row = _build_row(stock, gates, score_floor=request.min_score)
        if row is not None:
            results.append(row)

    limited = _rank(results, request.limit)
    titles = [d.title for d in defs]
    now = datetime.now(timezone.utc).isoformat()
    return ScreenResponse(
        generated_at=now,
        universe_size=universe_size(),
        fetched=len(stocks),
        screened=len(results),
        passed_gates=passed,
        criteria=titles,
        results=limited,
        disclaimer=DISCLAIMER,
        data_as_of_note=DATA_NOTE,
        mode="combination",
        active_criterion=None,
        active_criterion_title=" + ".join(d.short_title for d in defs),
    )


def run_all_lists(request: ScreenRequest) -> CriterionListBundle:
    """One fetch → every individual list + full combination."""
    # Force a single universe pull first so individual runs hit cache
    stocks = fetch_universe(force=request.refresh)
    fetched = len(stocks)
    # Subsequent calls must not force-refresh again
    cached_req = request.model_copy(update={"refresh": False})

    individual: dict[str, ScreenResponse] = {}
    for cdef in CRITERION_DEFS:
        individual[cdef.id.value] = run_individual_criterion(cdef.id, cached_req)

    combination = run_combination_of(list(COMBINATION_CRITERION_IDS), cached_req)
    now = datetime.now(timezone.utc).isoformat()
    return CriterionListBundle(
        generated_at=now,
        universe_size=universe_size(),
        fetched=fetched,
        disclaimer=DISCLAIMER,
        data_as_of_note=DATA_NOTE,
        individual=individual,
        combination=combination,
        criterion_catalog=criterion_catalog(),
    )


def detail(
    symbol: str,
    *,
    refresh: bool = False,
    min_promoter: float = 55.0,
    min_fii: float = 5.0,
    min_dii: float = 5.0,
):
    stock = fetch_one(symbol, force=refresh)
    if stock is None:
        return None
    gates = evaluate_gates(
        stock,
        min_promoter=min_promoter,
        min_fii=min_fii,
        min_dii=min_dii,
    )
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


# Silence unused import lint for UNIVERSE when only size is used externally
_ = UNIVERSE
