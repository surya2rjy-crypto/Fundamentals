"""FastAPI application for Q10 Multibagger Desk."""

from __future__ import annotations

import csv
import io
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from . import __version__
from .data_fetcher import cache_size, fetch_live
from .models import (
    DeskSummary,
    HealthResponse,
    StressTestRequest,
    StressTestResponse,
    ThemeId,
    WatchlistItem,
)
from .parameters import CATEGORY_LABELS, PARAMETERS, parameter_count
from .stress_test import CRITERIA_SUMMARY, DISCLAIMER, stress_test_stock
from .watchlist import (
    STOCKS,
    THEMES,
    get_stock,
    highest_conviction_symbols,
    top10_symbols,
)

app = FastAPI(
    title="Q10 Multibagger Desk",
    description=(
        "Stress-test Indian equities across 50+ parameters for quality multibagger "
        "potential: results, FII/DII, promoter holding, policy tailwinds, governance."
    ),
    version=__version__,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        product="Q10 Multibagger Desk",
        universe_size=len(STOCKS),
        parameter_count=parameter_count(),
    )


@app.get("/api/desk", response_model=DeskSummary)
def desk_summary() -> DeskSummary:
    return DeskSummary(
        product="Q10 Multibagger Desk",
        tagline="10/10 Quality Multibagger stress-test for Indian growth equities",
        criteria=CRITERIA_SUMMARY,
        parameter_count=parameter_count(),
        watchlist_count=len(STOCKS),
        theme_count=len(THEMES),
        highest_conviction=highest_conviction_symbols(),
        top10=top10_symbols(),
        disclaimer=DISCLAIMER,
    )


@app.get("/api/parameters")
def list_parameters():
    by_cat: dict[str, list] = {}
    for p in PARAMETERS:
        by_cat.setdefault(p.category.value, []).append(p.model_dump())
    return {
        "count": parameter_count(),
        "categories": [
            {"id": c.value, "label": CATEGORY_LABELS[c], "parameters": by_cat.get(c.value, [])}
            for c in CATEGORY_LABELS
        ],
        "hard_gates": [p.model_dump() for p in PARAMETERS if p.hard_gate],
    }


@app.get("/api/themes")
def list_themes():
    return {"themes": [t.model_dump() for t in THEMES]}


@app.get("/api/themes/{theme_id}")
def get_theme(theme_id: ThemeId):
    for t in THEMES:
        if t.id == theme_id:
            names = [s for s in STOCKS if s.theme == theme_id]
            return {
                "theme": t.model_dump(),
                "stocks": [
                    {
                        "symbol": s.symbol,
                        "name": s.name,
                        "stars": s.stars,
                        "sector": s.sector,
                        "promoter_pct": s.ownership.promoter_pct,
                        "results_grade": s.results.results_grade,
                    }
                    for s in names
                ],
            }
    raise HTTPException(status_code=404, detail="Theme not found")


@app.get("/api/watchlist")
def watchlist(top10_only: bool = False):
    rows = []
    for s in STOCKS:
        if top10_only and not s.in_top10:
            continue
        rows.append(
            WatchlistItem(
                rank=s.top10_rank or 99,
                symbol=s.symbol,
                name=s.name,
                sector=s.sector,
                theme=s.theme,
                stars=s.stars,
                results_grade=s.results.results_grade,
                promoter_pct=s.ownership.promoter_pct,
                fii_pct=s.ownership.fii_pct,
                dii_change=s.ownership.dii_change_qoq,
            )
        )
    rows.sort(key=lambda r: (0 if r.rank < 99 else 1, r.rank, -r.stars))
    return {"items": rows, "count": len(rows)}


@app.get("/api/stocks/{symbol}")
def stock_detail(symbol: str, refresh: bool = False):
    stock = get_stock(symbol)
    if not stock:
        raise HTTPException(status_code=404, detail=f"Unknown symbol: {symbol}")
    live = fetch_live(stock.symbol, stock.nse_ticker, refresh=refresh)
    result = stress_test_stock(stock, live)
    return {
        "profile": stock.model_dump(),
        "stress_test": result.model_dump(),
    }


@app.post("/api/stress-test", response_model=StressTestResponse)
def run_stress_test(body: StressTestRequest):
    symbols = body.symbols or [s.symbol for s in STOCKS]
    results = []
    for sym in symbols:
        stock = get_stock(sym)
        if not stock:
            continue
        if body.theme and stock.theme != body.theme:
            continue
        live = fetch_live(stock.symbol, stock.nse_ticker, refresh=body.refresh)
        result = stress_test_stock(stock, live)
        if body.require_hard_gates:
            # Allow soft passes; exclude only hard fails on promoter+governance combo severity
            hard_fails = [g for g in result.hard_gates if g.status.value == "fail"]
            critical = {g.id for g in hard_fails}
            # Still include but sort lower — filter only if min_score also fails
            if result.overall_score < body.min_score and "governance_clean" in critical:
                continue
        if result.overall_score < body.min_score:
            continue
        results.append(result)

    results.sort(key=lambda r: (-r.overall_score, -r.stars))
    return StressTestResponse(
        generated_at=datetime.now(timezone.utc).isoformat(),
        criteria_summary=CRITERIA_SUMMARY,
        parameter_count=parameter_count(),
        screened=len(results),
        results=results,
        disclaimer=DISCLAIMER,
    )


@app.get("/api/stress-test")
def run_stress_test_get(
    min_score: float = Query(default=7.0, ge=0, le=10),
    require_hard_gates: bool = True,
    refresh: bool = False,
    theme: ThemeId | None = None,
    top10_only: bool = False,
):
    symbols = top10_symbols() if top10_only else None
    return run_stress_test(
        StressTestRequest(
            symbols=symbols,
            min_score=min_score,
            require_hard_gates=require_hard_gates,
            refresh=refresh,
            theme=theme,
        )
    )


@app.get("/api/export.csv")
def export_csv(min_score: float = 0, top10_only: bool = False):
    symbols = top10_symbols() if top10_only else [s.symbol for s in STOCKS]
    rows = []
    for sym in symbols:
        stock = get_stock(sym)
        if not stock:
            continue
        live = fetch_live(stock.symbol, stock.nse_ticker, refresh=False)
        result = stress_test_stock(stock, live)
        if result.overall_score < min_score:
            continue
        rows.append(
            {
                "rank": stock.top10_rank or "",
                "symbol": stock.symbol,
                "name": stock.name,
                "sector": stock.sector,
                "theme": stock.theme.value,
                "stars": stock.stars,
                "overall_score": result.overall_score,
                "grade": result.grade,
                "multibagger_probability": result.multibagger_probability,
                "gates_passed": f"{result.gates_passed}/{result.gates_total}",
                "promoter_pct": stock.ownership.promoter_pct,
                "fii_pct": stock.ownership.fii_pct,
                "dii_change_qoq": stock.ownership.dii_change_qoq,
                "results_grade": stock.results.results_grade,
                "price": live.price,
                "market_cap_cr": live.market_cap_cr,
                "pe": live.pe,
                "roe": live.roe,
            }
        )

    buf = io.StringIO()
    if not rows:
        buf.write("no results\n")
    else:
        writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=q10_multibagger_desk.csv"},
    )


@app.get("/api/meta")
def meta():
    return {
        "product": "Q10 Multibagger Desk",
        "version": __version__,
        "cache_entries": cache_size(),
        "parameter_count": parameter_count(),
        "universe_size": len(STOCKS),
    }
