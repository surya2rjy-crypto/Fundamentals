"""FastAPI entrypoint for the Indian Fundamentals Screener."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .data_fetcher import cache_size, clear_cache, fetch_one
from .models import HealthResponse, ScreenRequest, ScreenResponse, StrategyType, UniverseItem
from .screener import list_strategies, run_screen
from .universe import NSE_UNIVERSE

app = FastAPI(
    title="Indian Fundamentals Screener",
    description=(
        "Professional screening framework for NSE equities across three mandates: "
        "buy-&-hold compounders, multibagger contenders, and sub-12-month swing candidates."
    ),
    version="1.0.0",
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
    refresh: bool = Query(False),
) -> ScreenResponse:
    return run_screen(
        ScreenRequest(
            strategy=strategy,
            limit=limit,
            min_score=min_score,
            refresh=refresh,
        )
    )


@app.get("/api/stock/{symbol}")
def stock_detail(symbol: str):
    meta = next((item for item in NSE_UNIVERSE if item["symbol"] == symbol.upper()), None)
    if meta is None:
        # Allow ad-hoc NSE symbols outside curated universe
        meta = {"symbol": symbol.upper(), "name": symbol.upper(), "sector": "Unknown"}
    metrics = fetch_one(meta, force=False)
    if metrics is None:
        raise HTTPException(status_code=404, detail=f"No data for {symbol}")
    return metrics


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
    from fastapi.responses import PlainTextResponse

    result = run_screen(
        ScreenRequest(strategy=strategy, limit=limit, min_score=min_score, refresh=False)
    )
    headers = [
        "rank",
        "symbol",
        "name",
        "sector",
        "price",
        "market_cap_cr",
        "pe",
        "roe",
        "revenue_growth",
        "earnings_growth",
        "debt_to_equity",
        "score",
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
            _csv(m.price),
            _csv(m.market_cap_cr),
            _csv(m.pe),
            _csv(m.roe),
            _csv(m.revenue_growth),
            _csv(m.earnings_growth),
            _csv(m.debt_to_equity),
            _csv(row.score.total),
            row.verdict,
            f'"{reasons}"',
        ]
        lines.append(",".join(values))
    return PlainTextResponse("\n".join(lines) + "\n", media_type="text/csv")


def _csv(value) -> str:
    if value is None:
        return ""
    return str(value)
