"""Dynamic scoring from live metrics (no static copy-paste priors)."""

from __future__ import annotations

from .models import CategoryScore, GateStatus, HardGateResult, LiveStock, ParamCategory
from .parameters import CATEGORY_LABELS
from .universe import FINANCIAL_SECTORS


def _clamp(x: float, lo: float = 0.0, hi: float = 10.0) -> float:
    return max(lo, min(hi, x))


def _growth_score(value: float | None, *, excellent: float, good: float) -> float:
    if value is None:
        return 5.0
    if value >= excellent:
        return 9.5
    if value >= good:
        return 8.2
    if value >= good / 2:
        return 6.8
    if value >= 0:
        return 5.5
    return 3.0


def score_categories(stock: LiveStock, gates: list[HardGateResult]) -> list[CategoryScore]:
    cats: list[CategoryScore] = []

    # Results
    r = (
        _growth_score(stock.revenue_growth_yoy, excellent=25, good=15)
        + _growth_score(stock.pat_growth_yoy, excellent=25, good=12)
        + _growth_score(stock.ebitda_growth_yoy, excellent=25, good=15)
    ) / 3
    cats.append(
        CategoryScore(
            category=ParamCategory.RESULTS,
            label=CATEGORY_LABELS[ParamCategory.RESULTS],
            score=round(r, 2),
            detail=f"{stock.results_grade} · {stock.latest_quarter or 'n/a'}",
        )
    )

    # Ownership
    prom = stock.promoter_pct or 0
    fii = stock.fii_pct or 0
    dii_chg = stock.dii_change_qoq
    o = 0.0
    o += 9.5 if prom >= 55 else 7.5 if prom >= 50 else 5.0 if prom >= 40 else 3.0
    o += 9.0 if fii >= 5 else 7.0 if (stock.fii_change_qoq or 0) >= 0.5 else 4.0
    o += 9.0 if (dii_chg is not None and dii_chg > 0) else 5.0
    o /= 3
    cats.append(
        CategoryScore(
            category=ParamCategory.OWNERSHIP,
            label=CATEGORY_LABELS[ParamCategory.OWNERSHIP],
            score=round(o, 2),
            detail=f"P {stock.promoter_pct}% · FII {stock.fii_pct}% · DII Δ {stock.dii_change_qoq}",
        )
    )

    # Macro
    macro = 9.0 if stock.theme.value in {"defence", "power", "ems", "specialty_chem"} else 6.0
    cats.append(
        CategoryScore(
            category=ParamCategory.MACRO,
            label=CATEGORY_LABELS[ParamCategory.MACRO],
            score=macro,
            detail=stock.theme.value,
        )
    )

    # Management proxy
    mgmt = _growth_score(stock.pat_growth_yoy, excellent=20, good=10)
    if stock.results_grade == "Excellent":
        mgmt = max(mgmt, 8.5)
    cats.append(
        CategoryScore(
            category=ParamCategory.MANAGEMENT,
            label=CATEGORY_LABELS[ParamCategory.MANAGEMENT],
            score=round(mgmt, 2),
            detail="Proxy from live results trajectory",
        )
    )

    # Governance
    gov_gate = next((g for g in gates if g.id == "governance"), None)
    gov = 9.0 if gov_gate and gov_gate.status == GateStatus.PASS else 3.0
    cats.append(
        CategoryScore(
            category=ParamCategory.GOVERNANCE,
            label=CATEGORY_LABELS[ParamCategory.GOVERNANCE],
            score=gov,
            detail="Denylist auto-check only",
        )
    )

    # Balance sheet
    if stock.sector in FINANCIAL_SECTORS:
        bs = 7.0
    else:
        de = stock.debt_to_equity
        if de is None:
            bs = 5.5
        elif de <= 0.3:
            bs = 9.5
        elif de <= 0.8:
            bs = 8.2
        elif de <= 1.5:
            bs = 6.5
        else:
            bs = 3.5
        if stock.free_cashflow_cr is not None:
            bs = _clamp(bs + (0.5 if stock.free_cashflow_cr >= 0 else -1.0))
    cats.append(
        CategoryScore(
            category=ParamCategory.BALANCE_SHEET,
            label=CATEGORY_LABELS[ParamCategory.BALANCE_SHEET],
            score=round(bs, 2),
        )
    )

    # Quality
    roe = stock.roe
    if roe is None:
        q = 5.5
    elif roe >= 20:
        q = 9.2
    elif roe >= 15:
        q = 8.2
    elif roe >= 10:
        q = 6.8
    else:
        q = 4.5
    if stock.profit_margin is not None and stock.profit_margin >= 12:
        q = _clamp(q + 0.4)
    cats.append(
        CategoryScore(
            category=ParamCategory.QUALITY,
            label=CATEGORY_LABELS[ParamCategory.QUALITY],
            score=round(q, 2),
            detail=f"ROE {roe}",
        )
    )

    # Growth runway
    mcap = stock.market_cap_cr
    if mcap is None:
        runway = 5.5
    elif mcap < 20000:
        runway = 9.0
    elif mcap < 60000:
        runway = 8.2
    elif mcap < 120000:
        runway = 7.0
    else:
        runway = 5.5
    runway = (runway + _growth_score(stock.revenue_growth_yoy, excellent=30, good=15)) / 2
    cats.append(
        CategoryScore(
            category=ParamCategory.GROWTH_RUNWAY,
            label=CATEGORY_LABELS[ParamCategory.GROWTH_RUNWAY],
            score=round(runway, 2),
        )
    )

    # Valuation
    pe = stock.pe
    if pe is None:
        val = 5.5
    elif pe <= 25:
        val = 8.5
    elif pe <= 40:
        val = 7.2
    elif pe <= 60:
        val = 6.0
    elif pe <= 90:
        val = 4.8
    else:
        val = 3.5
    cats.append(
        CategoryScore(
            category=ParamCategory.VALUATION,
            label=CATEGORY_LABELS[ParamCategory.VALUATION],
            score=round(val, 2),
            detail=f"PE {pe}",
        )
    )

    # Moat proxy — theme + margins
    moat = 7.0
    if stock.theme.value in {"defence", "ems", "specialty_chem"}:
        moat += 1.0
    if stock.ebitda_margin is not None and stock.ebitda_margin >= 15:
        moat += 0.8
    cats.append(
        CategoryScore(
            category=ParamCategory.MOAT,
            label=CATEGORY_LABELS[ParamCategory.MOAT],
            score=round(_clamp(moat), 2),
            detail="Proxy from theme + margins",
        )
    )

    # Multibagger probability category
    mb = (runway + r + o) / 3
    cats.append(
        CategoryScore(
            category=ParamCategory.MULTIBAGGER,
            label=CATEGORY_LABELS[ParamCategory.MULTIBAGGER],
            score=round(mb, 2),
        )
    )

    return cats


def overall_score(categories: list[CategoryScore], gates: list[HardGateResult]) -> float:
    if not categories:
        return 0.0
    base = sum(c.score for c in categories) / len(categories)
    fails = sum(1 for g in gates if g.status == GateStatus.FAIL)
    unknowns = sum(1 for g in gates if g.status == GateStatus.UNKNOWN)
    return round(_clamp(base - 0.35 * fails - 0.15 * unknowns), 2)


def grade_for(score: float) -> str:
    return f"{max(1, min(10, int(round(score))))}/10"


def multibagger_probability(score: float, gates: list[HardGateResult], stock: LiveStock) -> str:
    fails = sum(1 for g in gates if g.status == GateStatus.FAIL)
    if score >= 8.4 and fails == 0 and (stock.market_cap_cr or 0) < 80000:
        return "High"
    if score >= 7.8 and fails <= 1:
        return "Medium-High"
    if score >= 7.0:
        return "Medium"
    return "Speculative"


def why_text(stock: LiveStock, score: float, gates: list[HardGateResult]) -> str:
    passed = sum(g.status in {GateStatus.PASS, GateStatus.SOFT_PASS} for g in gates)
    return (
        f"Live screen score {score:.1f}/10 with {passed}/{len(gates)} gates cleared. "
        f"Promoter {stock.promoter_pct}% · FII {stock.fii_pct}% (Δ {stock.fii_change_qoq}) · "
        f"DII Δ {stock.dii_change_qoq} · Rev YoY {stock.revenue_growth_yoy}% · "
        f"PAT YoY {stock.pat_growth_yoy}% ({stock.latest_quarter}). "
        "Output will change when filings/quotes refresh."
    )
