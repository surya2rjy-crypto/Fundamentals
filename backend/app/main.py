"""FastAPI application for live Q10 Multibagger screener."""

from __future__ import annotations

import csv
import io
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from . import __version__
from .criteria_lists import COMBINATION_CRITERION_IDS, criterion_catalog
from .data_fetcher import cache_size, clear_cache
from .models import CriterionId, DeskSummary, HealthResponse, ScreenRequest, ThemeId
from .parameters import CATEGORY_LABELS, PARAMETERS, parameter_count
from .screener import (
    CRITERIA,
    DISCLAIMER,
    detail,
    run_all_lists,
    run_combination_of,
    run_individual_criterion,
    run_screen,
)
from .universe import UNIVERSE, universe_size
from .watchlist import THEMES

app = FastAPI(
    title="Q10 Multibagger Desk",
    description=(
        "Live Indian equity screener with individual criterion lists and a "
        "full combination list: promoter/FII/DII + quarterly results + policy themes."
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


def _screen_request(
    *,
    min_score: float,
    limit: int,
    theme: ThemeId | None,
    require_all_hard_gates: bool,
    allow_soft_pass: bool,
    min_promoter: float,
    min_fii: float,
    min_dii: float,
    refresh: bool,
    policy_themes_only: bool,
) -> ScreenRequest:
    return ScreenRequest(
        min_score=min_score,
        limit=limit,
        theme=theme,
        require_all_hard_gates=require_all_hard_gates,
        allow_soft_pass=allow_soft_pass,
        min_promoter=min_promoter,
        min_fii=min_fii,
        min_dii=min_dii,
        refresh=refresh,
        policy_themes_only=policy_themes_only,
    )


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        product="Q10 Multibagger Desk",
        universe_size=universe_size(),
        cache_entries=cache_size(),
    )


@app.get("/api/desk", response_model=DeskSummary)
def desk_summary() -> DeskSummary:
    return DeskSummary(
        product="Q10 Multibagger Desk",
        tagline=(
            "Individual criterion lists + full combination — rankings change as "
            "shareholding & results update"
        ),
        criteria=CRITERIA,
        parameter_count=parameter_count(),
        universe_size=universe_size(),
        theme_count=len(THEMES),
        mode="individual_and_combination",
        disclaimer=DISCLAIMER,
    )


@app.get("/api/criteria")
def list_criteria():
    """Named individual screens matching the research mandate."""
    return {
        "criteria": [c.model_dump() for c in criterion_catalog()],
        "combination_default": [c.value for c in COMBINATION_CRITERION_IDS],
        "note": (
            "Use /api/screen/individual/{id} for one list, "
            "/api/screen/lists for every list + combination, "
            "or /api/screen/combination for the AND screen."
        ),
    }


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
        "note": "Category framework is fixed; scores are computed from live data each run.",
    }


@app.get("/api/themes")
def list_themes():
    return {"themes": [t.model_dump() for t in THEMES]}


@app.get("/api/universe")
def list_universe():
    return {"count": universe_size(), "items": UNIVERSE}


@app.post("/api/screen")
@app.get("/api/screen")
def screen(
    min_score: float = Query(default=7.0, ge=0, le=10),
    limit: int = Query(default=25, ge=5, le=100),
    theme: ThemeId | None = None,
    require_all_hard_gates: bool = True,
    allow_soft_pass: bool = True,
    min_promoter: float = Query(default=55.0, ge=0, le=100),
    min_fii: float = Query(default=5.0, ge=0, le=100),
    min_dii: float = Query(default=5.0, ge=0, le=100),
    refresh: bool = False,
    policy_themes_only: bool = True,
):
    """Full combination screen (all hard gates)."""
    return run_screen(
        _screen_request(
            min_score=min_score,
            limit=limit,
            theme=theme,
            require_all_hard_gates=require_all_hard_gates,
            allow_soft_pass=allow_soft_pass,
            min_promoter=min_promoter,
            min_fii=min_fii,
            min_dii=min_dii,
            refresh=refresh,
            policy_themes_only=policy_themes_only,
        )
    )


@app.get("/api/screen/individual/{criterion_id}")
def screen_individual(
    criterion_id: CriterionId,
    min_score: float = Query(default=0.0, ge=0, le=10),
    limit: int = Query(default=40, ge=5, le=100),
    theme: ThemeId | None = None,
    allow_soft_pass: bool = True,
    min_promoter: float = Query(default=55.0, ge=0, le=100),
    min_fii: float = Query(default=5.0, ge=0, le=100),
    min_dii: float = Query(default=5.0, ge=0, le=100),
    refresh: bool = False,
    policy_themes_only: bool = True,
):
    """Individual criterion list — stocks matching one mandate pillar."""
    try:
        return run_individual_criterion(
            criterion_id,
            _screen_request(
                min_score=min_score,
                limit=limit,
                theme=theme,
                require_all_hard_gates=False,
                allow_soft_pass=allow_soft_pass,
                min_promoter=min_promoter,
                min_fii=min_fii,
                min_dii=min_dii,
                refresh=refresh,
                policy_themes_only=policy_themes_only,
            ),
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown criterion: {criterion_id}") from exc


@app.get("/api/screen/combination")
def screen_combination(
    criteria: str = Query(
        default="",
        description="Comma-separated CriterionId values; empty = full mandate",
    ),
    min_score: float = Query(default=7.0, ge=0, le=10),
    limit: int = Query(default=25, ge=5, le=100),
    theme: ThemeId | None = None,
    allow_soft_pass: bool = True,
    min_promoter: float = Query(default=55.0, ge=0, le=100),
    min_fii: float = Query(default=5.0, ge=0, le=100),
    min_dii: float = Query(default=5.0, ge=0, le=100),
    refresh: bool = False,
    policy_themes_only: bool = True,
):
    """AND-combination of selected criteria (or full mandate if none selected)."""
    ids: list[CriterionId] = []
    if criteria.strip():
        for part in criteria.split(","):
            part = part.strip()
            if not part:
                continue
            try:
                ids.append(CriterionId(part))
            except ValueError as exc:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unknown criterion id: {part}",
                ) from exc
    else:
        ids = list(COMBINATION_CRITERION_IDS)

    return run_combination_of(
        ids,
        _screen_request(
            min_score=min_score,
            limit=limit,
            theme=theme,
            require_all_hard_gates=True,
            allow_soft_pass=allow_soft_pass,
            min_promoter=min_promoter,
            min_fii=min_fii,
            min_dii=min_dii,
            refresh=refresh,
            policy_themes_only=policy_themes_only,
        ),
    )


@app.get("/api/screen/lists")
def screen_lists(
    min_score: float = Query(default=0.0, ge=0, le=10),
    combination_min_score: float = Query(default=7.0, ge=0, le=10),
    limit: int = Query(default=40, ge=5, le=100),
    theme: ThemeId | None = None,
    allow_soft_pass: bool = True,
    min_promoter: float = Query(default=55.0, ge=0, le=100),
    min_fii: float = Query(default=5.0, ge=0, le=100),
    min_dii: float = Query(default=5.0, ge=0, le=100),
    refresh: bool = False,
    policy_themes_only: bool = True,
):
    """Bundle: every individual criterion list + full combination list."""
    bundle = run_all_lists(
        _screen_request(
            min_score=min_score,
            limit=limit,
            theme=theme,
            require_all_hard_gates=True,
            allow_soft_pass=allow_soft_pass,
            min_promoter=min_promoter,
            min_fii=min_fii,
            min_dii=min_dii,
            refresh=refresh,
            policy_themes_only=policy_themes_only,
        )
    )
    if combination_min_score != min_score:
        combo_req = _screen_request(
            min_score=combination_min_score,
            limit=limit,
            theme=theme,
            require_all_hard_gates=True,
            allow_soft_pass=allow_soft_pass,
            min_promoter=min_promoter,
            min_fii=min_fii,
            min_dii=min_dii,
            refresh=False,
            policy_themes_only=policy_themes_only,
        )
        bundle.combination = run_combination_of(list(COMBINATION_CRITERION_IDS), combo_req)
    return bundle


@app.get("/api/stress-test")
def stress_test_alias(
    min_score: float = 7.0,
    refresh: bool = False,
    theme: ThemeId | None = None,
    top10_only: bool = False,
    require_hard_gates: bool = True,
):
    resp = run_screen(
        ScreenRequest(
            min_score=min_score,
            limit=10 if top10_only else 25,
            theme=theme,
            require_all_hard_gates=require_hard_gates,
            refresh=refresh,
        )
    )
    return resp


@app.get("/api/watchlist")
def watchlist_alias(top10_only: bool = True):
    """Dynamic top names from the latest combination screen — not a fixed list."""
    resp = run_screen(
        ScreenRequest(min_score=0, limit=10 if top10_only else 25, require_all_hard_gates=True)
    )
    items = []
    for r in resp.results:
        items.append(
            {
                "rank": r.rank,
                "symbol": r.symbol,
                "name": r.name,
                "sector": r.sector,
                "theme": r.theme,
                "stars": round(r.overall_score / 2, 1),
                "results_grade": r.stock.results_grade,
                "promoter_pct": r.stock.promoter_pct,
                "fii_pct": r.stock.fii_pct,
                "dii_pct": r.stock.dii_pct,
                "dii_change": r.stock.dii_change_qoq,
                "overall_score": r.overall_score,
                "grade": r.grade,
                "multibagger_probability": r.multibagger_probability,
                "gates_passed": r.gates_passed,
                "gates_total": r.gates_total,
            }
        )
    return {"items": items, "count": len(items), "generated_at": resp.generated_at, "mode": "live"}


@app.get("/api/stocks/{symbol}")
def stock_detail(symbol: str, refresh: bool = False):
    row = detail(symbol, refresh=refresh)
    if row is None:
        raise HTTPException(status_code=404, detail=f"Unknown symbol: {symbol}")
    return {"profile": row.stock.model_dump(), "stress_test": row.model_dump(), "mode": "live"}


@app.post("/api/cache/clear")
def cache_clear():
    clear_cache()
    return {"status": "cleared", "at": datetime.now(timezone.utc).isoformat()}


@app.get("/api/export.csv")
def export_csv(
    min_score: float = 0,
    require_all_hard_gates: bool = True,
    refresh: bool = False,
    mode: str = Query(default="combination", description="combination | individual:<id>"),
):
    if mode.startswith("individual:"):
        cid = mode.split(":", 1)[1]
        try:
            criterion = CriterionId(cid)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=f"Unknown criterion: {cid}") from exc
        resp = run_individual_criterion(
            criterion,
            ScreenRequest(min_score=min_score, limit=100, refresh=refresh),
        )
        filename = f"q10_{cid}.csv"
    else:
        resp = run_screen(
            ScreenRequest(
                min_score=min_score,
                limit=100,
                require_all_hard_gates=require_all_hard_gates,
                refresh=refresh,
            )
        )
        filename = "q10_combination.csv"

    rows = []
    for r in resp.results:
        s = r.stock
        rows.append(
            {
                "rank": r.rank,
                "symbol": r.symbol,
                "name": r.name,
                "sector": r.sector,
                "theme": r.theme.value,
                "score": r.overall_score,
                "grade": r.grade,
                "gates": f"{r.gates_passed}/{r.gates_total}",
                "multibagger_probability": r.multibagger_probability,
                "promoter_pct": s.promoter_pct,
                "fii_pct": s.fii_pct,
                "dii_pct": s.dii_pct,
                "promoter_change_qoq": s.promoter_change_qoq,
                "fii_change_qoq": s.fii_change_qoq,
                "dii_change_qoq": s.dii_change_qoq,
                "revenue_growth_yoy": s.revenue_growth_yoy,
                "pat_growth_yoy": s.pat_growth_yoy,
                "results_grade": s.results_grade,
                "latest_quarter": s.latest_quarter,
                "shareholding_as_of": s.shareholding_as_of,
                "price": s.price,
                "market_cap_cr": s.market_cap_cr,
                "pe": s.pe,
                "roe": s.roe,
                "debt_to_equity": s.debt_to_equity,
                "mode": resp.mode,
                "list": resp.active_criterion_title or "combination",
            }
        )
    buf = io.StringIO()
    if not rows:
        buf.write("no_results\n")
    else:
        writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
