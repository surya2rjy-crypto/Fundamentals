"""Institutional 100-point scorecard for Indian equities.

Weights (user framework):
  Sector Outlook 15 · Government Support 10 · Revenue Growth 10 · Profit Growth 10
  ROE/ROCE 10 · Cash Flow 10 · Debt 10 · Management Quality 10
  Valuation 10 · Technical Strength 5
"""

from __future__ import annotations

from typing import Any, Optional

from .models import ScoreBreakdown, StockMetrics, StrategyType
from .sectors import (
    FUNDAMENTAL_THRESHOLDS,
    SCORECARD_WEIGHTS,
    get_sector,
    research_sector_for_symbol,
)
from .universe import FINANCIAL_SECTORS


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def _is_financial(sector: str) -> bool:
    return sector in FINANCIAL_SECTORS


def _research_meta(m: StockMetrics) -> dict:
    if m.research_sector_id and m.research_sector_id != "other":
        found = get_sector(m.research_sector_id)
        if found:
            return found
    return research_sector_for_symbol(m.symbol, m.sector)


def _growth_band(value: Optional[float], bands: dict[str, float]) -> float:
    if value is None:
        return 45.0
    if value >= bands["excellent"]:
        return 95.0
    if value >= bands["ideal"]:
        return 80.0
    if value >= bands["minimum"]:
        return 65.0
    if value >= bands["minimum"] * 0.5:
        return 45.0
    if value >= 0:
        return 30.0
    return 15.0


def score_sector_outlook(m: StockMetrics) -> tuple[float, list[str]]:
    meta = _research_meta(m)
    tier = meta.get("tier", 3)
    gp = meta.get("growth_probability", 2)
    reasons: list[str] = []
    if tier == 1:
        score = 70 + gp * 5  # 95 at 5★
        reasons.append(f"Tier-1 sector: {meta.get('name')}")
    elif tier == 2:
        score = 55 + gp * 4
        reasons.append(f"Tier-2 sector: {meta.get('name')}")
    else:
        score = 35 + gp * 5
        if meta.get("id") != "other":
            reasons.append(f"Tier-3 / opportunistic: {meta.get('name')}")
        else:
            reasons.append("Sector not in high-conviction research map")
    return _clamp(score), reasons


def score_government_support(m: StockMetrics) -> tuple[float, list[str]]:
    meta = _research_meta(m)
    policies = meta.get("policies") or []
    n = len(policies)
    reasons: list[str] = []
    if n >= 3:
        score = 95.0
        reasons.append(f"Strong policy stack ({n} programmes)")
    elif n == 2:
        score = 80.0
        reasons.append("Multiple policy tailwinds")
    elif n == 1:
        score = 65.0
        reasons.append("Single policy linkage")
    else:
        score = 35.0
    return score, reasons


def score_revenue_growth(rev: Optional[float]) -> float:
    return _growth_band(rev, FUNDAMENTAL_THRESHOLDS["sales_growth"])


def score_profit_growth(earn: Optional[float]) -> float:
    return _growth_band(earn, FUNDAMENTAL_THRESHOLDS["profit_growth"])


def score_roe_roce(roe: Optional[float], roa: Optional[float]) -> tuple[float, list[str]]:
    """ROE primary; ROA as soft ROCE proxy when true ROCE unavailable."""
    reasons: list[str] = []
    bands = FUNDAMENTAL_THRESHOLDS["roe"]
    if roe is None and roa is None:
        return 45.0, reasons
    if roe is not None:
        base = _growth_band(roe, bands)
        if roe >= bands["excellent"]:
            reasons.append(f"Excellent ROE {roe:.1f}%")
        elif roe >= bands["ideal"]:
            reasons.append(f"Strong ROE {roe:.1f}%")
    else:
        base = 50.0
    if roa is not None and roa >= 8:
        base = _clamp(base + 5)
    return base, reasons


def score_cash_flow(fcf_cr: Optional[float], mcap_cr: Optional[float]) -> tuple[float, list[str]]:
    reasons: list[str] = []
    if fcf_cr is None:
        return 50.0, reasons  # neutral — Yahoo often sparse
    if fcf_cr > 0:
        score = 78.0
        reasons.append("Positive free cash flow")
        if mcap_cr and mcap_cr > 0 and (fcf_cr / mcap_cr) >= 0.04:
            score = 92.0
            reasons.append("Healthy FCF yield vs mcap")
        return score, reasons
    return 25.0, ["Negative free cash flow"]


def score_debt(de: Optional[float], sector: str) -> tuple[float, list[str]]:
    flags: list[str] = []
    if _is_financial(sector):
        return 70.0, ["Financials — leverage scored neutrally"]
    bands = FUNDAMENTAL_THRESHOLDS["debt_equity"]
    if de is None:
        return 55.0, flags
    if de <= bands["ideal"]:
        return 95.0, ["Conservative D/E"]
    if de <= bands["good"]:
        return 80.0, ["Manageable D/E"]
    if de <= bands["avoid"]:
        return 50.0, flags
    if de <= 1.5:
        flags.append("Elevated debt/equity")
        return 30.0, flags
    flags.append("High leverage")
    return 12.0, flags


def score_management_proxy(m: StockMetrics) -> tuple[float, list[str]]:
    """
    Proxy for management quality using observable capital outcomes.
    True assessment still requires annual-report reading (guidance, allocation).
    """
    reasons: list[str] = []
    score = 55.0
    if m.roe is not None and m.roe >= 18:
        score += 15
        reasons.append("High ROE suggests disciplined capital use")
    elif m.roe is not None and m.roe < 10:
        score -= 15
    if m.free_cashflow_cr is not None and m.free_cashflow_cr > 0:
        score += 10
    if m.debt_to_equity is not None and not _is_financial(m.sector):
        if m.debt_to_equity > 1.2:
            score -= 15
        elif m.debt_to_equity < 0.4:
            score += 5
    if m.profit_margin is not None and m.profit_margin >= 12:
        score += 8
    return _clamp(score), reasons


def score_valuation(pe: Optional[float], pb: Optional[float], growth: Optional[float]) -> tuple[float, list[str]]:
    reasons: list[str] = []
    score = 55.0
    peg_bands = FUNDAMENTAL_THRESHOLDS["peg"]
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
        if growth is not None and growth > 0 and pe > 0:
            peg = pe / growth
            if peg < peg_bands["ideal"]:
                score = _clamp(score + 12)
                reasons.append(f"Attractive PEG ~{peg:.2f}")
            elif peg < peg_bands["good"]:
                score = _clamp(score + 5)
            elif peg > 3:
                score = _clamp(score - 12)
                reasons.append(f"Rich PEG ~{peg:.2f}")
    elif pb is not None:
        if pb < 2:
            score = 75.0
        elif pb < 4:
            score = 60.0
        elif pb < 8:
            score = 45.0
        else:
            score = 30.0
    return score, reasons


def score_technical(m: StockMetrics, *, swing_mode: bool = False) -> tuple[float, list[str]]:
    reasons: list[str] = []
    pos = m.position_in_52w_range
    dist = m.distance_from_high_pct
    score = 50.0

    if pos is not None:
        if swing_mode:
            if 55 <= pos <= 85:
                score = 88.0
                reasons.append("Constructive 52w setup")
            elif 40 <= pos < 55:
                score = 70.0
            elif pos > 92:
                score = 42.0
                reasons.append("Extended near highs")
            elif pos < 30:
                score = 30.0
            else:
                score = 60.0
        else:
            # Longer horizon: prefer not broken trends
            if pos >= 50:
                score = 75.0
            elif pos >= 30:
                score = 55.0
            else:
                score = 35.0
                reasons.append("Weak 52w relative position")

    if dist is not None and swing_mode:
        if 4 <= dist <= 18:
            score = _clamp(score + 8)
            reasons.append("Pullback window from highs")
        elif dist < 2:
            score = _clamp(score - 10)

    if m.avg_volume is not None and m.avg_volume >= 300_000:
        score = _clamp(score + 4)

    return _clamp(score), reasons


def build_institutional_score(
    m: StockMetrics,
    *,
    strategy: StrategyType,
) -> ScoreBreakdown:
    reasons: list[str] = []
    flags: list[str] = []
    parts: dict[str, float] = {}

    sector_s, r = score_sector_outlook(m)
    parts["sector_outlook"] = sector_s
    reasons.extend(r)

    gov_s, r = score_government_support(m)
    parts["government_support"] = gov_s
    reasons.extend(r)

    parts["revenue_growth"] = score_revenue_growth(m.revenue_growth)
    if m.revenue_growth is not None and m.revenue_growth >= 20:
        reasons.append(f"Revenue growth {m.revenue_growth:.1f}%")

    parts["profit_growth"] = score_profit_growth(m.earnings_growth)
    if m.earnings_growth is not None and m.earnings_growth >= 25:
        reasons.append(f"Profit/EPS growth {m.earnings_growth:.1f}%")

    roe_s, r = score_roe_roce(m.roe, m.roa)
    parts["roe_roce"] = roe_s
    reasons.extend(r)

    cf_s, r = score_cash_flow(m.free_cashflow_cr, m.market_cap_cr)
    parts["cash_flow"] = cf_s
    reasons.extend(r)
    if m.free_cashflow_cr is not None and m.free_cashflow_cr < 0:
        flags.append("Negative FCF")

    debt_s, r = score_debt(m.debt_to_equity, m.sector)
    parts["debt"] = debt_s
    flags.extend([x for x in r if "Elevated" in x or "High" in x or "Financials" in x])
    reasons.extend([x for x in r if "Conservative" in x or "Manageable" in x])

    mgmt_s, r = score_management_proxy(m)
    parts["management_quality"] = mgmt_s
    reasons.extend(r)

    val_s, r = score_valuation(m.pe, m.pb, m.earnings_growth)
    parts["valuation"] = val_s
    reasons.extend(r)

    swing_mode = strategy == StrategyType.SWING
    tech_s, r = score_technical(m, swing_mode=swing_mode)
    parts["technical_strength"] = tech_s
    reasons.extend(r)

    # Strategy tilt: re-weight slightly without breaking the 100-pt model
    weights = dict(SCORECARD_WEIGHTS)
    if strategy == StrategyType.MULTIBAGGER:
        weights["revenue_growth"] = 12
        weights["profit_growth"] = 12
        weights["valuation"] = 8
        weights["technical_strength"] = 3
        weights["sector_outlook"] = 15
        # keep sum 100
        weights["management_quality"] = 10
        weights["cash_flow"] = 8
        weights["debt"] = 10
        weights["roe_roce"] = 10
        weights["government_support"] = 12
    elif strategy == StrategyType.SWING:
        weights["technical_strength"] = 15
        weights["revenue_growth"] = 12
        weights["profit_growth"] = 12
        weights["sector_outlook"] = 12
        weights["valuation"] = 8
        weights["cash_flow"] = 6
        weights["debt"] = 8
        weights["management_quality"] = 7
        weights["roe_roce"] = 8
        weights["government_support"] = 12
    # buy_hold keeps canonical weights

    total = 0.0
    for key, weight in weights.items():
        total += parts[key] * (weight / 100.0)

    # Multibagger soft penalty for mega-caps
    if strategy == StrategyType.MULTIBAGGER and m.market_cap_cr and m.market_cap_cr > 100000:
        total = _clamp(total - 8)
        flags.append("Mega-cap — limited fresh multibagger asymmetry")

    quality = (parts["roe_roce"] + parts["management_quality"] + parts["cash_flow"]) / 3
    growth = (parts["revenue_growth"] + parts["profit_growth"]) / 2
    balance = (parts["debt"] + parts["cash_flow"]) / 2

    # Deduplicate reasons preserving order
    seen: set[str] = set()
    uniq_reasons: list[str] = []
    for item in reasons:
        if item not in seen:
            seen.add(item)
            uniq_reasons.append(item)

    return ScoreBreakdown(
        total=round(_clamp(total), 1),
        quality=round(quality, 1),
        growth=round(growth, 1),
        valuation=round(parts["valuation"], 1),
        balance_sheet=round(balance, 1),
        momentum=round(parts["technical_strength"], 1),
        liquidity=round(parts["sector_outlook"], 1),
        sector_outlook=round(parts["sector_outlook"], 1),
        government_support=round(parts["government_support"], 1),
        revenue_growth_score=round(parts["revenue_growth"], 1),
        profit_growth_score=round(parts["profit_growth"], 1),
        roe_roce_score=round(parts["roe_roce"], 1),
        cash_flow_score=round(parts["cash_flow"], 1),
        debt_score=round(parts["debt"], 1),
        management_score=round(parts["management_quality"], 1),
        technical_score=round(parts["technical_strength"], 1),
        category_scores=parts,
        weights_used=weights,
        reasons=uniq_reasons[:6],
        flags=flags[:4],
    )


def interpret_score(total: float) -> str:
    if total >= 90:
        return "Exceptional — detailed research priority"
    if total >= 80:
        return "Strong candidate"
    if total >= 70:
        return "Worth watching"
    return "Usually avoid unless special situation"


def scorecard_meta() -> dict[str, Any]:
    return {
        "weights": SCORECARD_WEIGHTS,
        "thresholds": FUNDAMENTAL_THRESHOLDS,
        "interpretation": [
            {"range": "90–100", "label": "Exceptional candidate for detailed research"},
            {"range": "80–89", "label": "Strong candidate"},
            {"range": "70–79", "label": "Worth watching"},
            {"range": "Below 70", "label": "Usually avoid unless special situation"},
        ],
        "note": (
            "Management quality uses observable proxies (ROE, FCF, leverage, margins). "
            "Always corroborate with annual reports, related-party disclosures and guidance track record."
        ),
    }
