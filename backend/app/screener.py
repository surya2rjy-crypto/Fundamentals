"""Orchestrate screening and 3-stage institutional pipeline."""

from __future__ import annotations

from datetime import datetime, timezone

from .criteria import (
    STRATEGY_CATALOG,
    fit_label,
    methodology_bullets,
    passes_hard_filters,
    score_interpretation,
    score_stock,
    verdict_for,
)
from .data_fetcher import fetch_universe
from .models import (
    PipelineResponse,
    PipelineStageResult,
    ScreenRequest,
    ScreenResponse,
    ScreenedStock,
    StrategyType,
)
from .sectors import PIPELINE_STAGES, research_sector_for_symbol
from .universe import NSE_UNIVERSE


DISCLAIMER = (
    "Educational research framework only — not investment advice. "
    "Market data is sourced from public Yahoo Finance feeds and may be delayed "
    "or incomplete versus NSE/BSE filings. Sector theses cite Budget 2026-27 / "
    "PIB and industry reports; they are not return guarantees. Always verify "
    "primary sources before acting."
)


def list_strategies():
    return list(STRATEGY_CATALOG.values())


def _enrich_metrics(metrics):
    meta = research_sector_for_symbol(metrics.symbol, metrics.sector)
    metrics.research_sector_id = meta.get("id")
    metrics.research_tier = meta.get("tier")
    return metrics


def _to_screened(rank: int, metrics, strategy: StrategyType, stage: int | None = None) -> ScreenedStock:
    score = score_stock(strategy, metrics)
    return ScreenedStock(
        rank=rank,
        metrics=metrics,
        score=score,
        verdict=verdict_for(score.total),
        fit=fit_label(strategy),
        interpretation=score_interpretation(score.total),
        pipeline_stage=stage,
    )


def _filter_universe(request: ScreenRequest, metrics_list):
    out = []
    for m in metrics_list:
        m = _enrich_metrics(m)
        if request.sectors:
            allowed = {s.lower() for s in request.sectors}
            if m.sector.lower() not in allowed:
                continue
        if request.research_sector_ids:
            if m.research_sector_id not in request.research_sector_ids:
                continue
        if request.tier_max is not None and m.research_tier is not None:
            if m.research_tier > request.tier_max:
                continue
        out.append(m)
    return out


def run_screen(request: ScreenRequest) -> ScreenResponse:
    metrics_list = fetch_universe(force=request.refresh)
    metrics_list = _filter_universe(request, metrics_list)

    screened: list[ScreenedStock] = []
    for metrics in metrics_list:
        if not passes_hard_filters(request.strategy, metrics):
            continue
        item = _to_screened(0, metrics, request.strategy)
        if item.score.total < request.min_score:
            continue
        screened.append(item)

    screened.sort(key=lambda item: item.score.total, reverse=True)
    limited = screened[: request.limit]
    for idx, item in enumerate(limited, start=1):
        item.rank = idx

    meta = STRATEGY_CATALOG[request.strategy]
    return ScreenResponse(
        strategy=meta,
        generated_at=datetime.now(timezone.utc).isoformat(),
        universe_size=len(NSE_UNIVERSE),
        screened=len(metrics_list),
        results=limited,
        methodology_summary=methodology_bullets(request.strategy),
        disclaimer=DISCLAIMER,
    )


def run_pipeline(strategy: StrategyType, refresh: bool = False) -> PipelineResponse:
    """
    Stage 1: broad hard filters + min score 55 → up to 100
    Stage 2: deeper score ≥ 70 → up to 20
    Stage 3: valuation+technical tilt score ≥ 78 → up to 5
    """
    metrics_list = [_enrich_metrics(m) for m in fetch_universe(force=refresh)]

    # Prefer policy-supported sectors in the pipeline
    stage1_pool = []
    for m in metrics_list:
        if not passes_hard_filters(strategy, m):
            continue
        # Soft prefer tier 1-2 but allow strong tier-3
        item = _to_screened(0, m, strategy, stage=1)
        if item.score.total < 55:
            continue
        if m.research_tier and m.research_tier > 2 and item.score.total < 72:
            continue
        stage1_pool.append(item)

    stage1_pool.sort(key=lambda x: x.score.total, reverse=True)
    stage1 = stage1_pool[:100]
    for i, item in enumerate(stage1, 1):
        item.rank = i
        item.pipeline_stage = 1

    stage2 = [x for x in stage1 if x.score.total >= 70][:20]
    for i, item in enumerate(stage2, 1):
        item.rank = i
        item.pipeline_stage = 2

    # Stage 3: require valuation not broken + technical not collapsed
    stage3 = []
    for item in stage2:
        if item.score.total < 78:
            continue
        if item.score.valuation < 35 and strategy != StrategyType.MULTIBAGGER:
            continue
        if strategy == StrategyType.SWING and item.score.technical_score < 50:
            continue
        stage3.append(item)
    stage3 = stage3[:5]
    for i, item in enumerate(stage3, 1):
        item.rank = i
        item.pipeline_stage = 3

    stage_meta = {s["stage"]: s for s in PIPELINE_STAGES}
    stages = [
        PipelineStageResult(
            stage=1,
            name=stage_meta[1]["name"],
            from_count=stage_meta[1]["from_count"],
            to_count=stage_meta[1]["to_count"],
            focus=stage_meta[1]["focus"],
            candidate_count=len(stage1),
            results=stage1[:25],  # preview
        ),
        PipelineStageResult(
            stage=2,
            name=stage_meta[2]["name"],
            from_count=stage_meta[2]["from_count"],
            to_count=stage_meta[2]["to_count"],
            focus=stage_meta[2]["focus"],
            candidate_count=len(stage2),
            results=stage2,
        ),
        PipelineStageResult(
            stage=3,
            name=stage_meta[3]["name"],
            from_count=stage_meta[3]["from_count"],
            to_count=stage_meta[3]["to_count"],
            focus=stage_meta[3]["focus"],
            candidate_count=len(stage3),
            results=stage3,
        ),
    ]

    return PipelineResponse(
        strategy=STRATEGY_CATALOG[strategy],
        generated_at=datetime.now(timezone.utc).isoformat(),
        universe_size=len(NSE_UNIVERSE),
        stages=stages,
        high_conviction=stage3,
        disclaimer=DISCLAIMER,
    )
