"""Strategy catalog, hard filters, and scoring entrypoints."""

from __future__ import annotations

from .models import ScoreBreakdown, StockMetrics, StrategyMeta, StrategyType
from .scorecard import build_institutional_score, interpret_score
from .universe import FINANCIAL_SECTORS


STRATEGY_CATALOG: dict[StrategyType, StrategyMeta] = {
    StrategyType.BUY_HOLD: StrategyMeta(
        id=StrategyType.BUY_HOLD,
        title="Buy & Hold — Fundamentally Strong",
        horizon="1–2 years (core)",
        tagline="Own quality businesses riding sector tailwinds",
        objective=(
            "Identify fundamentally strong Indian companies in policy-supported "
            "growth sectors with durable ROE/ROCE, healthy cash conversion, "
            "conservative leverage and valuations that do not require heroic assumptions."
        ),
        key_filters=[
            "Prefer Tier-1 / Tier-2 sectors with government support",
            "Sales growth ≥ 15% (ideal ≥ 20%); profit growth ≥ 20%",
            "ROE ≥ 15%, ROCE bias ≥ 18%",
            "Debt/Equity ideally < 0.5 (sector-aware); FCF constructive",
            "100-point scorecard ≥ 70 before deep research",
        ],
        risk_note=(
            "Quality + sector support does not eliminate drawdowns. Reassess if "
            "margins, cash conversion or competitive position deteriorate."
        ),
    ),
    StrategyType.MULTIBAGGER: StrategyMeta(
        id=StrategyType.MULTIBAGGER,
        title="Multibagger Contenders",
        horizon="1–2 years (asymmetric)",
        tagline="High growth + efficiency where runway still exists",
        objective=(
            "Surface small/mid businesses where >20–25% growth, ROCE >20%, "
            "capacity expansion / order books, and structural policy support can "
            "compound equity value — accepting higher volatility and miss-rate."
        ),
        key_filters=[
            "Small/mid-cap runway (typically ₹2,000–₹80,000 Cr)",
            "Revenue growth > 20–25%; profit growth > 25% preferred",
            "ROCE/ROE bias > 20% when disclosed",
            "Low debt; capacity expansion or strong order book preferred",
            "Industry growing faster than GDP + government policy link",
        ],
        risk_note=(
            "No checklist guarantees a multibagger. These filters raise odds only. "
            "Position sizing and thesis tracking are mandatory."
        ),
    ),
    StrategyType.SWING: StrategyMeta(
        id=StrategyType.SWING,
        title="Swing Candidates",
        horizon="Under 12 months",
        tagline="Fundamentals + improving technicals",
        objective=(
            "Combine quarterly fundamental momentum with constructive price "
            "structure for holds measured in weeks to months — not decades."
        ),
        key_filters=[
            "Quarterly sales > 15% / profit > 20% bias when available",
            "Healthy balance sheet — avoid distress",
            "Price constructive vs 52-week range; prefer pullback windows",
            "Liquidity adequate for clean entry/exit",
            "Sector momentum preferred (Tier-1/2)",
        ],
        risk_note=(
            "Swing setups fail quickly around events. Use stops, respect liquidity, "
            "and never confuse a swing score with a long-term ownership warrant."
        ),
    ),
}


def score_stock(strategy: StrategyType, metrics: StockMetrics) -> ScoreBreakdown:
    return build_institutional_score(metrics, strategy=strategy)


def verdict_for(score: float) -> str:
    if score >= 90:
        return "Exceptional"
    if score >= 80:
        return "Strong Fit"
    if score >= 70:
        return "Good Fit"
    if score >= 60:
        return "Watchlist"
    return "Weak Fit"


def fit_label(strategy: StrategyType) -> str:
    return {
        StrategyType.BUY_HOLD: "1–2Y fundamentally strong hold profile",
        StrategyType.MULTIBAGGER: "1–2Y asymmetric multibagger profile",
        StrategyType.SWING: "Sub-12M swing profile",
    }[strategy]


def methodology_bullets(strategy: StrategyType) -> list[str]:
    return STRATEGY_CATALOG[strategy].key_filters


def score_interpretation(total: float) -> str:
    return interpret_score(total)


def passes_hard_filters(strategy: StrategyType, m: StockMetrics) -> bool:
    if m.price is None or m.price <= 0:
        return False

    if strategy == StrategyType.BUY_HOLD:
        if m.market_cap_cr is not None and m.market_cap_cr < 5000:
            return False
        if m.roe is not None and m.roe < 8:
            return False
        if m.debt_to_equity is not None and m.sector not in FINANCIAL_SECTORS:
            if m.debt_to_equity > 2.0:
                return False
        return True

    if strategy == StrategyType.MULTIBAGGER:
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
        if not growth_ok and (m.roe is None or m.roe < 15):
            return False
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
