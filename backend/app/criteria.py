"""Strategy definitions and scoring for Indian equity screens."""

from __future__ import annotations

from typing import Optional

from .models import ScoreBreakdown, StockMetrics, StrategyMeta, StrategyType
from .universe import FINANCIAL_SECTORS


STRATEGY_CATALOG: dict[StrategyType, StrategyMeta] = {
    StrategyType.BUY_HOLD: StrategyMeta(
        id=StrategyType.BUY_HOLD,
        title="Buy & Hold Compounders",
        horizon="3–5+ years",
        tagline="Businesses you can own through cycles",
        objective=(
            "Identify fundamentally strong, cash-generative companies with durable "
            "returns on capital, conservative leverage, and valuations that do not "
            "require heroic growth assumptions."
        ),
        key_filters=[
            "Prefer ROE ≥ 15% with healthy profit margins",
            "Conservative leverage (ex-banks/NBFCs)",
            "Large/mid liquid names (market cap typically ≥ ₹10,000 Cr)",
            "Sustainable growth with positive free cash flow bias",
            "Valuation discipline — avoid extreme multiples without quality offset",
        ],
        risk_note=(
            "Long-horizon quality does not remove drawdown risk. Reassess thesis "
            "if ROE, cash conversion, or competitive position deteriorates."
        ),
    ),
    StrategyType.MULTIBAGGER: StrategyMeta(
        id=StrategyType.MULTIBAGGER,
        title="Multibagger Contenders",
        horizon="3–7 years (asymmetric)",
        tagline="Growth + capital efficiency at a workable price",
        objective=(
            "Surface smaller and mid-sized businesses where high growth, improving "
            "economics, and reinvestment runway can compound equity value — accepting "
            "higher volatility and failure rate."
        ),
        key_filters=[
            "Bias to small/mid caps (typically ₹2,000–₹80,000 Cr)",
            "Strong revenue and/or earnings growth",
            "High capital efficiency when available (ROE/ROA)",
            "Manageable leverage for the sector",
            "Growth not fully exhausted by valuation",
        ],
        risk_note=(
            "Multibagger screens are probabilistic. Many high-growth names never "
            "compound; position sizing and thesis tracking are essential."
        ),
    ),
    StrategyType.SWING: StrategyMeta(
        id=StrategyType.SWING,
        title="Swing Candidates",
        horizon="Under 12 months",
        tagline="Liquid strength with a tactical entry window",
        objective=(
            "Find fundamentally supported, liquid stocks showing relative strength "
            "and a usable pullback from highs — suitable for swing holds measured "
            "in weeks to months, not decades."
        ),
        key_filters=[
            "Adequate liquidity (average volume)",
            "Positive fundamental momentum (growth / margins)",
            "Price in upper half of 52-week range but not fully extended",
            "Prefer names with room from 52-week high for mean-reversion entries",
            "Market cap typically ≥ ₹5,000 Cr for cleaner execution",
        ],
        risk_note=(
            "Swing setups can fail quickly around events and market regime shifts. "
            "Use stops, respect liquidity, and do not confuse a swing score with a "
            "long-term ownership warrant."
        ),
    ),
}


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def _is_financial(sector: str) -> bool:
    return sector in FINANCIAL_SECTORS


def _score_roe(roe: Optional[float], *, floor: float, target: float) -> float:
    if roe is None:
        return 45.0  # neutral when missing
    if roe < floor:
        return _clamp(20 + (roe / floor) * 25)
    if roe >= target:
        return _clamp(80 + min(roe - target, 20))
    return _clamp(45 + ((roe - floor) / (target - floor)) * 35)


def _score_leverage(de: Optional[float], sector: str) -> tuple[float, list[str]]:
    flags: list[str] = []
    if _is_financial(sector):
        return 70.0, ["Financial sector — leverage scored neutrally"]
    if de is None:
        return 55.0, []
    if de <= 0.3:
        return 95.0, ["Conservative balance sheet"]
    if de <= 0.6:
        return 80.0, ["Manageable leverage"]
    if de <= 1.0:
        return 55.0, []
    if de <= 1.5:
        flags.append("Elevated debt/equity")
        return 35.0, flags
    flags.append("High leverage")
    return 15.0, flags


def _score_growth(rev: Optional[float], earn: Optional[float], *, aggressive: bool) -> float:
    parts: list[float] = []
    for value, weight in ((rev, 0.45), (earn, 0.55)):
        if value is None:
            continue
        if aggressive:
            if value >= 40:
                parts.append(95 * weight)
            elif value >= 25:
                parts.append(80 * weight)
            elif value >= 15:
                parts.append(65 * weight)
            elif value >= 8:
                parts.append(45 * weight)
            else:
                parts.append(25 * weight)
        else:
            if value >= 20:
                parts.append(90 * weight)
            elif value >= 12:
                parts.append(75 * weight)
            elif value >= 6:
                parts.append(60 * weight)
            elif value >= 0:
                parts.append(45 * weight)
            else:
                parts.append(25 * weight)
    if not parts:
        return 50.0
    # Renormalise if one leg missing
    total_weight = 0.45 * (rev is not None) + 0.55 * (earn is not None)
    return _clamp(sum(parts) / total_weight)


def _score_valuation(pe: Optional[float], pb: Optional[float], growth: Optional[float]) -> float:
    score = 55.0
    if pe is not None:
        if pe <= 0:
            score = 25.0
        elif pe < 18:
            score = 88.0
        elif pe < 28:
            score = 72.0
        elif pe < 40:
            score = 55.0
        elif pe < 55:
            score = 38.0
        else:
            score = 22.0
        # Soft PEG adjustment when earnings growth is available
        if growth is not None and growth > 0 and pe > 0:
            peg = pe / growth
            if peg < 0.8:
                score = _clamp(score + 12)
            elif peg < 1.2:
                score = _clamp(score + 6)
            elif peg > 2.5:
                score = _clamp(score - 10)
    elif pb is not None:
        if pb < 2:
            score = 75.0
        elif pb < 4:
            score = 60.0
        elif pb < 8:
            score = 45.0
        else:
            score = 30.0
    return score


def _score_margins(margin: Optional[float]) -> float:
    if margin is None:
        return 50.0
    if margin >= 20:
        return 90.0
    if margin >= 12:
        return 75.0
    if margin >= 6:
        return 60.0
    if margin >= 2:
        return 45.0
    return 25.0


def _score_fcf(fcf: Optional[float], mcap: Optional[float]) -> float:
    if fcf is None:
        return 50.0
    if fcf > 0:
        if mcap and mcap > 0 and (fcf / mcap) > 0.04:
            return 90.0
        return 75.0
    return 30.0


def _score_mcap_for_buyhold(mcap: Optional[float]) -> float:
    if mcap is None:
        return 45.0
    if mcap >= 100000:
        return 85.0
    if mcap >= 25000:
        return 80.0
    if mcap >= 10000:
        return 70.0
    if mcap >= 5000:
        return 50.0
    return 30.0


def _score_mcap_for_multibagger(mcap: Optional[float]) -> tuple[float, list[str]]:
    flags: list[str] = []
    if mcap is None:
        return 50.0, flags
    if 2000 <= mcap <= 50000:
        return 90.0, ["Sweet-spot mid/small market cap"]
    if 50000 < mcap <= 100000:
        return 65.0, ["Larger mid-cap — multibagger bar is higher"]
    if mcap > 100000:
        flags.append("Large-cap — limited asymmetric upside")
        return 35.0, flags
    if mcap < 2000:
        flags.append("Micro-cap liquidity / disclosure risk")
        return 55.0, flags
    return 50.0, flags


def _score_swing_setup(m: StockMetrics) -> tuple[float, list[str]]:
    reasons: list[str] = []
    score = 50.0
    pos = m.position_in_52w_range
    dist = m.distance_from_high_pct

    if pos is not None:
        if 55 <= pos <= 85:
            score = 88.0
            reasons.append("Constructive 52-week range position")
        elif 40 <= pos < 55:
            score = 70.0
            reasons.append("Recovering from mid-range")
        elif pos > 90:
            score = 45.0
            reasons.append("Extended near 52-week high")
        elif pos < 30:
            score = 35.0
            reasons.append("Weak relative range — avoid catching knives")
        else:
            score = 60.0

    if dist is not None:
        if 4 <= dist <= 18:
            score = _clamp(score + 8)
            reasons.append("Pullback window from highs")
        elif dist < 2:
            score = _clamp(score - 12)
        elif dist > 30:
            score = _clamp(score - 8)

    return score, reasons


def _score_liquidity(avg_volume: Optional[float], mcap: Optional[float]) -> float:
    score = 50.0
    if avg_volume is not None:
        if avg_volume >= 1_000_000:
            score = 90.0
        elif avg_volume >= 300_000:
            score = 75.0
        elif avg_volume >= 100_000:
            score = 60.0
        else:
            score = 35.0
    if mcap is not None:
        if mcap >= 20000:
            score = _clamp(score + 5)
        elif mcap < 5000:
            score = _clamp(score - 10)
    return score


def score_buy_hold(m: StockMetrics) -> ScoreBreakdown:
    reasons: list[str] = []
    flags: list[str] = []

    quality = (
        0.55 * _score_roe(m.roe, floor=12, target=20)
        + 0.45 * _score_margins(m.profit_margin)
    )
    growth = _score_growth(m.revenue_growth, m.earnings_growth, aggressive=False)
    valuation = _score_valuation(m.pe, m.pb, m.earnings_growth)
    leverage_score, lev_flags = _score_leverage(m.debt_to_equity, m.sector)
    fcf_score = _score_fcf(m.free_cashflow_cr, m.market_cap_cr)
    balance = 0.6 * leverage_score + 0.4 * fcf_score
    size = _score_mcap_for_buyhold(m.market_cap_cr)

    flags.extend(lev_flags)
    if m.roe is not None and m.roe >= 18:
        reasons.append(f"Strong ROE {m.roe:.1f}%")
    if m.free_cashflow_cr is not None and m.free_cashflow_cr > 0:
        reasons.append("Positive free cash flow")
    if m.revenue_growth is not None and m.revenue_growth >= 10:
        reasons.append(f"Revenue growth {m.revenue_growth:.1f}%")
    if m.pe is not None and m.pe < 30:
        reasons.append(f"Reasonable PE {m.pe:.1f}x")
    if m.market_cap_cr is not None and m.market_cap_cr < 10000:
        flags.append("Below preferred buy-&-hold size filter")

    total = (
        0.28 * quality
        + 0.18 * growth
        + 0.18 * valuation
        + 0.22 * balance
        + 0.14 * size
    )
    return ScoreBreakdown(
        total=round(_clamp(total), 1),
        quality=round(quality, 1),
        growth=round(growth, 1),
        valuation=round(valuation, 1),
        balance_sheet=round(balance, 1),
        momentum=0.0,
        liquidity=round(size, 1),
        reasons=reasons[:4],
        flags=flags[:3],
    )


def score_multibagger(m: StockMetrics) -> ScoreBreakdown:
    reasons: list[str] = []
    flags: list[str] = []

    quality = _score_roe(m.roe, floor=14, target=22)
    growth = _score_growth(m.revenue_growth, m.earnings_growth, aggressive=True)
    valuation = _score_valuation(m.pe, m.pb, m.earnings_growth)
    leverage_score, lev_flags = _score_leverage(m.debt_to_equity, m.sector)
    mcap_score, mcap_flags = _score_mcap_for_multibagger(m.market_cap_cr)
    margin = _score_margins(m.profit_margin)

    flags.extend(lev_flags)
    flags.extend(mcap_flags)

    if m.earnings_growth is not None and m.earnings_growth >= 25:
        reasons.append(f"High earnings growth {m.earnings_growth:.1f}%")
    if m.revenue_growth is not None and m.revenue_growth >= 18:
        reasons.append(f"Strong revenue growth {m.revenue_growth:.1f}%")
    if m.roe is not None and m.roe >= 18:
        reasons.append(f"Capital efficient ROE {m.roe:.1f}%")
    if m.market_cap_cr is not None and 2000 <= m.market_cap_cr <= 50000:
        reasons.append("Market-cap runway for compounding")

    total = (
        0.18 * quality
        + 0.34 * growth
        + 0.16 * valuation
        + 0.12 * leverage_score
        + 0.12 * mcap_score
        + 0.08 * margin
    )
    return ScoreBreakdown(
        total=round(_clamp(total), 1),
        quality=round(quality, 1),
        growth=round(growth, 1),
        valuation=round(valuation, 1),
        balance_sheet=round(leverage_score, 1),
        momentum=0.0,
        liquidity=round(mcap_score, 1),
        reasons=reasons[:4],
        flags=flags[:3],
    )


def score_swing(m: StockMetrics) -> ScoreBreakdown:
    reasons: list[str] = []
    flags: list[str] = []

    setup, setup_reasons = _score_swing_setup(m)
    reasons.extend(setup_reasons)
    liquidity = _score_liquidity(m.avg_volume, m.market_cap_cr)
    growth = _score_growth(m.revenue_growth, m.earnings_growth, aggressive=False)
    quality = 0.5 * _score_roe(m.roe, floor=10, target=18) + 0.5 * _score_margins(m.profit_margin)
    valuation = _score_valuation(m.pe, m.pb, m.earnings_growth)

    if m.avg_volume is not None and m.avg_volume >= 500_000:
        reasons.append("Liquid for swing execution")
    if m.earnings_growth is not None and m.earnings_growth > 0:
        reasons.append("Positive earnings momentum")
    if m.market_cap_cr is not None and m.market_cap_cr < 5000:
        flags.append("Smaller float — wider spreads possible")
    if m.beta is not None and m.beta > 1.4:
        flags.append("High beta — expect sharper swings")

    total = (
        0.30 * setup
        + 0.22 * liquidity
        + 0.20 * growth
        + 0.16 * quality
        + 0.12 * valuation
    )
    return ScoreBreakdown(
        total=round(_clamp(total), 1),
        quality=round(quality, 1),
        growth=round(growth, 1),
        valuation=round(valuation, 1),
        balance_sheet=0.0,
        momentum=round(setup, 1),
        liquidity=round(liquidity, 1),
        reasons=reasons[:4],
        flags=flags[:3],
    )


def score_stock(strategy: StrategyType, metrics: StockMetrics) -> ScoreBreakdown:
    if strategy == StrategyType.BUY_HOLD:
        return score_buy_hold(metrics)
    if strategy == StrategyType.MULTIBAGGER:
        return score_multibagger(metrics)
    return score_swing(metrics)


def verdict_for(score: float) -> str:
    if score >= 80:
        return "Strong Fit"
    if score >= 70:
        return "Good Fit"
    if score >= 60:
        return "Watchlist"
    return "Weak Fit"


def fit_label(strategy: StrategyType) -> str:
    return {
        StrategyType.BUY_HOLD: "Long-term compounder profile",
        StrategyType.MULTIBAGGER: "Asymmetric growth profile",
        StrategyType.SWING: "Tactical swing profile",
    }[strategy]


def methodology_bullets(strategy: StrategyType) -> list[str]:
    return STRATEGY_CATALOG[strategy].key_filters
