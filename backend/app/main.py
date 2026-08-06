"""FastAPI entrypoint — NiveshLens Institutional Indian Stock Framework."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse

from .criteria import STRATEGY_CATALOG
from .data_fetcher import cache_size, clear_cache, fetch_one
from .models import (
    HealthResponse,
    PipelineResponse,
    ScreenRequest,
    ScreenResponse,
    StrategyType,
    UniverseItem,
)
from .scorecard import scorecard_meta
from .screener import list_strategies, run_pipeline, run_screen
from .positive_stack import build_positive_stack, get_positive_sector_detail
from .sectors import (
    CHECKLISTS,
    GOVERNMENT_POLICIES,
    MACRO_SNAPSHOT,
    PIPELINE_STAGES,
    SECTORS,
    get_sector,
    research_sector_for_symbol,
    sectors_by_tier,
)
from .universe import NSE_UNIVERSE

app = FastAPI(
    title="NiveshLens — Indian Stock Selection Framework",
    description=(
        "Institutional-style research desk: Macro → Government → Sector → "
        "Industry → Fundamentals → Valuation → Technical. Three mandates: "
        "buy & hold (1–2Y), multibagger (1–2Y asymmetric), swing (<1Y)."
    ),
    version="2.0.0",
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
        universe_size=len(NSE_UNIVERSE),
        cache_entries=cache_size(),
    )


@app.get("/api/strategies")
def strategies():
    return {"strategies": list_strategies()}


@app.get("/api/framework")
def framework():
    return {
        "macro": MACRO_SNAPSHOT,
        "policies": GOVERNMENT_POLICIES,
        "pipeline": PIPELINE_STAGES,
        "scorecard": scorecard_meta(),
        "checklists": CHECKLISTS,
        "workflow": MACRO_SNAPSHOT["workflow"],
    }


@app.get("/api/sectors")
def sectors(tier: int | None = Query(None, ge=1, le=3)):
    items = sectors_by_tier(tier)
    return {
        "count": len(items),
        "tiers": {
            "1": "Highest conviction — policy + capex + structural demand",
            "2": "Strong structural demand — selective",
            "3": "Opportunistic / cyclical — higher timing risk",
        },
        "sectors": items,
        "policies": GOVERNMENT_POLICIES,
    }


@app.get("/api/sectors/{sector_id}")
def sector_detail(sector_id: str):
    sector = get_sector(sector_id)
    if sector is None:
        raise HTTPException(status_code=404, detail="Sector not found")
    policy_map = {p["id"]: p for p in GOVERNMENT_POLICIES}
    linked = [policy_map[pid] for pid in sector.get("policies", []) if pid in policy_map]
    return {"sector": sector, "linked_policies": linked}


@app.get("/api/checklists")
def checklists():
    return CHECKLISTS


@app.get("/api/scorecard")
def scorecard():
    return scorecard_meta()


@app.get("/api/positive-stack")
def positive_stack():
    """Full Macro → Government → Sector → Fundamentals → Valuation → Technical
    stack with only positively aligned sectors and positive gates."""
    return build_positive_stack()


@app.get("/api/positive-stack/sectors/{sector_id}")
def positive_stack_sector(sector_id: str):
    detail = get_positive_sector_detail(sector_id)
    if detail is None:
        raise HTTPException(
            status_code=404,
            detail="Sector not in the positive macro+government+sector filter",
        )
    return detail


@app.get("/api/universe", response_model=list[UniverseItem])
def universe() -> list[UniverseItem]:
    return [UniverseItem(**item) for item in NSE_UNIVERSE]


@app.post("/api/screen", response_model=ScreenResponse)
def screen(request: ScreenRequest) -> ScreenResponse:
    try:
        return run_screen(request)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/screen/{strategy}", response_model=ScreenResponse)
def screen_get(
    strategy: StrategyType,
    limit: int = Query(25, ge=5, le=100),
    min_score: float = Query(55, ge=0, le=100),
    tier_max: int | None = Query(None, ge=1, le=3),
    refresh: bool = Query(False),
) -> ScreenResponse:
    return run_screen(
        ScreenRequest(
            strategy=strategy,
            limit=limit,
            min_score=min_score,
            tier_max=tier_max,
            refresh=refresh,
        )
    )


@app.get("/api/pipeline/{strategy}", response_model=PipelineResponse)
def pipeline(
    strategy: StrategyType,
    refresh: bool = Query(False),
) -> PipelineResponse:
    try:
        return run_pipeline(strategy, refresh=refresh)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/stock/{symbol}")
def stock_detail(symbol: str, strategy: StrategyType = Query(StrategyType.BUY_HOLD)):
    meta = next((item for item in NSE_UNIVERSE if item["symbol"] == symbol.upper()), None)
    if meta is None:
        meta = {"symbol": symbol.upper(), "name": symbol.upper(), "sector": "Unknown"}
    metrics = fetch_one(meta, force=False)
    if metrics is None:
        raise HTTPException(status_code=404, detail=f"No data for {symbol}")

    from .screener import _enrich_metrics, _to_screened

    metrics = _enrich_metrics(metrics)
    screened = _to_screened(1, metrics, strategy)
    research = research_sector_for_symbol(metrics.symbol, metrics.sector)
    return {
        "metrics": metrics,
        "score": screened.score,
        "verdict": screened.verdict,
        "interpretation": screened.interpretation,
        "fit": screened.fit,
        "research_sector": research,
        "strategy": STRATEGY_CATALOG[strategy],
        "checklist_hints": {
            "buy_hold": CHECKLISTS["buy_hold"]["items"][:6],
            "red_flags": CHECKLISTS["red_flags"]["items"][:6],
        },
    }


@app.post("/api/cache/clear")
def cache_clear():
    clear_cache()
    return {"cleared": True}


@app.get("/api/screen/{strategy}/csv")
def screen_csv(
    strategy: StrategyType,
    limit: int = Query(25, ge=5, le=100),
    min_score: float = Query(55, ge=0, le=100),
):
    result = run_screen(
        ScreenRequest(strategy=strategy, limit=limit, min_score=min_score, refresh=False)
    )
    headers = [
        "rank",
        "symbol",
        "name",
        "sector",
        "research_tier",
        "price",
        "market_cap_cr",
        "pe",
        "roe",
        "revenue_growth",
        "earnings_growth",
        "debt_to_equity",
        "score",
        "sector_outlook",
        "government_support",
        "verdict",
        "reasons",
    ]
    lines = [",".join(headers)]
    for row in result.results:
        m = row.metrics
        reasons = "; ".join(row.score.reasons).replace(",", " ")
        values = [
            str(row.rank),
            m.symbol,
            f'"{m.name}"',
            m.sector,
            str(m.research_tier or ""),
            _csv(m.price),
            _csv(m.market_cap_cr),
            _csv(m.pe),
            _csv(m.roe),
            _csv(m.revenue_growth),
            _csv(m.earnings_growth),
            _csv(m.debt_to_equity),
            _csv(row.score.total),
            _csv(row.score.sector_outlook),
            _csv(row.score.government_support),
            row.verdict,
            f'"{reasons}"',
        ]
        lines.append(",".join(values))
    return PlainTextResponse("\n".join(lines) + "\n", media_type="text/csv")


def _csv(value) -> str:
    if value is None:
        return ""
    return str(value)
