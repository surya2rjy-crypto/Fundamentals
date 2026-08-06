"""Orchestrate universe fetch + strategy scoring."""

from __future__ import annotations

from datetime import datetime, timezone

from .criteria import (
    STRATEGY_CATALOG,
    fit_label,
    methodology_bullets,
    score_stock,
    verdict_for,
)
from .data_fetcher import fetch_universe
from .models import ScreenRequest, ScreenResponse, ScreenedStock, StrategyType
from .universe import NSE_UNIVERSE


DISCLAIMER = (
    "Educational screening framework only — not investment advice. "
    "Indian market data is sourced from public Yahoo Finance feeds and may be "
    "delayed, incomplete, or inconsistent with exchange filings. Always verify "
    "against primary sources (NSE/BSE filings, annual reports) before acting."
)


def list_strategies():
    return list(STRATEGY_CATALOG.values())


def run_screen(request: ScreenRequest) -> ScreenResponse:
    metrics_list = fetch_universe(force=request.refresh)
    if request.sectors:
        allowed = {s.lower() for s in request.sectors}
        metrics_list = [m for m in metrics_list if m.sector.lower() in allowed]

    screened: list[ScreenedStock] = []
    for metrics in metrics_list:
        # Hard gates per strategy to keep results focused
        if not passes_hard_filters(request.strategy, metrics):
            continue
        score = score_stock(request.strategy, metrics)
        if score.total < request.min_score:
            continue
        screened.append(
            ScreenedStock(
                rank=0,
                metrics=metrics,
                score=score,
                verdict=verdict_for(score.total),
                fit=fit_label(request.strategy),
            )
        )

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


def passes_hard_filters(strategy: StrategyType, m) -> bool:
    if m.price is None or m.price <= 0:
        return False

    if strategy == StrategyType.BUY_HOLD:
        if m.market_cap_cr is not None and m.market_cap_cr < 5000:
            return False
        if m.roe is not None and m.roe < 8:
            return False
        if m.debt_to_equity is not None and m.sector not in {
            "Banking",
            "NBFC",
            "Financials",
            "Fintech",
        }:
            if m.debt_to_equity > 2.0:
                return False
        return True

    if strategy == StrategyType.MULTIBAGGER:
        # Keep asymmetric runway — mega-caps rarely deliver fresh multibaggers.
        if m.market_cap_cr is not None and m.market_cap_cr > 100000:
            return False
        if m.market_cap_cr is not None and m.market_cap_cr < 1500:
            return False
        if m.earnings_growth is not None and m.earnings_growth < -5:
            return False
        growth_ok = False
        if m.revenue_growth is not None and m.revenue_growth >= 8:
            growth_ok = True
        if m.earnings_growth is not None and m.earnings_growth >= 10:
            growth_ok = True
        # Keep names with missing growth if ROE is strong (data gaps)
        if not growth_ok and (m.roe is None or m.roe < 15):
            return False
        # Require at least one fundamental anchor when Yahoo data is sparse
        if (
            m.roe is None
            and m.pe is None
            and m.revenue_growth is None
            and m.earnings_growth is None
        ):
            return False
        return True

    # Swing
    if m.market_cap_cr is not None and m.market_cap_cr < 3000:
        return False
    if m.avg_volume is not None and m.avg_volume < 50_000:
        return False
    if m.position_in_52w_range is not None and m.position_in_52w_range < 25:
        return False
    return True
