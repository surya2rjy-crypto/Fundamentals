"""Hard-gate evaluation and 50+ parameter stress-test engine."""

from __future__ import annotations

from .models import (
    CategoryScore,
    Conviction,
    GateStatus,
    HardGateResult,
    LiveMetrics,
    ParamCategory,
    ParameterScore,
    StockProfile,
    StressTestResult,
)
from .parameters import CATEGORY_LABELS, PARAMETERS, parameter_count
from .watchlist import SCORE_PRIORS


def _clamp(value: float, low: float = 0.0, high: float = 10.0) -> float:
    return max(low, min(high, value))


def evaluate_hard_gates(stock: StockProfile) -> list[HardGateResult]:
    o = stock.ownership
    r = stock.results
    gates: list[HardGateResult] = []

    # Results quality
    rev = r.revenue_growth_yoy
    if rev is not None and rev >= 15:
        gates.append(
            HardGateResult(
                id="rev_growth_quality",
                label="Strong Q1 revenue growth",
                status=GateStatus.PASS,
                value=f"{rev:.1f}% YoY",
                requirement="Prefer ≥15% YoY or Excellent/Strong grade",
            )
        )
    elif r.results_grade in {"Excellent", "Strong"}:
        gates.append(
            HardGateResult(
                id="rev_growth_quality",
                label="Strong Q1 revenue growth",
                status=GateStatus.SOFT_PASS,
                value=f"{r.results_grade} grade" + (f", {rev:.1f}% YoY" if rev is not None else ""),
                requirement="Prefer ≥15% YoY or Excellent/Strong grade",
                detail="Grade carries the gate when growth is moderate",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="rev_growth_quality",
                label="Strong Q1 revenue growth",
                status=GateStatus.FAIL,
                value=f"{rev}% YoY" if rev is not None else r.results_grade,
                requirement="Prefer ≥15% YoY or Excellent/Strong grade",
            )
        )

    pat = r.pat_growth_yoy
    if pat is not None and pat >= 12:
        status = GateStatus.PASS
    elif r.results_grade in {"Excellent", "Strong"}:
        status = GateStatus.SOFT_PASS
    else:
        status = GateStatus.FAIL
    gates.append(
        HardGateResult(
            id="pat_quality",
            label="PAT / earnings quality",
            status=status,
            value=f"{pat:.1f}% YoY" if pat is not None else r.results_grade,
            requirement="Positive PAT trajectory / Strong+ results",
        )
    )

    # Promoter >55%
    prom = o.promoter_pct
    if prom is not None and prom >= 55:
        gates.append(
            HardGateResult(
                id="promoter_holding",
                label="Promoter holding >55%",
                status=GateStatus.PASS,
                value=f"{prom:.1f}%",
                requirement="≥55% (soft pass if exceptionally high quality slightly below)",
            )
        )
    elif prom is not None and prom >= 50 and stock.stars >= 4.5:
        gates.append(
            HardGateResult(
                id="promoter_holding",
                label="Promoter holding >55%",
                status=GateStatus.SOFT_PASS,
                value=f"{prom:.1f}%",
                requirement="≥55% (soft pass if exceptionally high quality slightly below)",
                detail="Slightly below 55% but exceptional quality / institutional sponsorship",
            )
        )
    elif prom is not None and prom >= 40 and stock.theme.value in {"defence", "ems"} and stock.stars >= 4.0:
        gates.append(
            HardGateResult(
                id="promoter_holding",
                label="Promoter holding >55%",
                status=GateStatus.SOFT_PASS,
                value=f"{prom:.1f}%",
                requirement="≥55% (soft pass if exceptionally high quality slightly below)",
                detail="Theme-leader soft pass — promoter-led / high institutional quality",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="promoter_holding",
                label="Promoter holding >55%",
                status=GateStatus.FAIL,
                value=f"{prom:.1f}%" if prom is not None else "n/a",
                requirement="≥55% (soft pass if exceptionally high quality slightly below)",
            )
        )

    # FII >5% or meaningful increase
    fii = o.fii_pct
    fii_chg = o.fii_change_qoq or 0.0
    if (fii is not None and fii >= 5) or fii_chg >= 0.5:
        gates.append(
            HardGateResult(
                id="fii_presence",
                label="FII >5% or meaningful increase",
                status=GateStatus.PASS,
                value=f"{fii:.1f}%" + (f" (Δ {fii_chg:+.1f}pp)" if fii_chg else ""),
                requirement="FII ≥5% OR meaningful QoQ increase",
            )
        )
    elif fii is not None and fii >= 3.5 and fii_chg > 0:
        gates.append(
            HardGateResult(
                id="fii_presence",
                label="FII >5% or meaningful increase",
                status=GateStatus.SOFT_PASS,
                value=f"{fii:.1f}% (Δ {fii_chg:+.1f}pp)",
                requirement="FII ≥5% OR meaningful QoQ increase",
                detail="Building FII interest but still under 5%",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="fii_presence",
                label="FII >5% or meaningful increase",
                status=GateStatus.FAIL,
                value=f"{fii}%" if fii is not None else "n/a",
                requirement="FII ≥5% OR meaningful QoQ increase",
            )
        )

    # DII increasing
    dii_chg = o.dii_change_qoq
    if dii_chg is not None and dii_chg > 0:
        gates.append(
            HardGateResult(
                id="dii_trend",
                label="DII holding increasing",
                status=GateStatus.PASS,
                value=f"Δ {dii_chg:+.1f}pp QoQ",
                requirement="DII stake rising in recent quarter",
            )
        )
    elif dii_chg is not None and dii_chg == 0 and (o.dii_pct or 0) >= 8:
        gates.append(
            HardGateResult(
                id="dii_trend",
                label="DII holding increasing",
                status=GateStatus.SOFT_PASS,
                value=f"Flat; stock {o.dii_pct:.1f}%",
                requirement="DII stake rising in recent quarter",
                detail="Stable high DII base",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="dii_trend",
                label="DII holding increasing",
                status=GateStatus.FAIL,
                value=f"Δ {dii_chg}" if dii_chg is not None else "n/a",
                requirement="DII stake rising in recent quarter",
            )
        )

    # Governance
    gov_note = stock.governance_note.lower()
    if not stock.red_flags and (
        "strong" in gov_note or "clean" in gov_note or "no major" in gov_note
    ):
        gov_status = GateStatus.PASS
    elif not stock.red_flags:
        gov_status = GateStatus.SOFT_PASS
    else:
        gov_status = GateStatus.FAIL
    gates.append(
        HardGateResult(
            id="governance_clean",
            label="Clean governance reputation",
            status=gov_status,
            value="No major flags" if not stock.red_flags else f"{len(stock.red_flags)} flag(s)",
            requirement="No major fraud / accounting controversies",
            detail=stock.governance_note,
        )
    )
    gates.append(
        HardGateResult(
            id="no_major_red_flags",
            label="No major red flags",
            status=GateStatus.PASS if not stock.red_flags else GateStatus.FAIL,
            value="Clear" if not stock.red_flags else "; ".join(stock.red_flags),
            requirement="No unresolved promoter / auditor / fraud issues",
        )
    )

    # Policy
    if stock.policy_drivers:
        gates.append(
            HardGateResult(
                id="policy_alignment",
                label="Government policy tailwind",
                status=GateStatus.PASS,
                value=", ".join(stock.policy_drivers[:2]),
                requirement="Clear macro / policy alignment",
                detail=stock.macro_tailwind,
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="policy_alignment",
                label="Government policy tailwind",
                status=GateStatus.FAIL,
                value="None mapped",
                requirement="Clear macro / policy alignment",
            )
        )

    # Con call
    outlook = stock.con_call_outlook.lower()
    if any(w in outlook for w in ("positive", "excellent", "strong", "bullish", "constructive", "confident", "optimistic")):
        gates.append(
            HardGateResult(
                id="con_call_positive",
                label="Positive conference-call outlook",
                status=GateStatus.PASS,
                value="Constructive",
                requirement="Forward commentary supportive of growth",
                detail=stock.con_call_outlook,
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="con_call_positive",
                label="Positive conference-call outlook",
                status=GateStatus.SOFT_PASS if outlook else GateStatus.FAIL,
                value="Measured",
                requirement="Forward commentary supportive of growth",
                detail=stock.con_call_outlook,
            )
        )

    # Compound horizon
    gates.append(
        HardGateResult(
            id="compound_horizon",
            label="2–5 year compound opportunity",
            status=GateStatus.PASS if stock.growth_runway_yrs else GateStatus.FAIL,
            value=stock.growth_runway_yrs,
            requirement="Credible multi-year earnings power upside",
            detail=stock.why_multibagger,
        )
    )

    return gates


def _blend_with_live(score: float, param_id: str, live: LiveMetrics) -> float:
    """Nudge research priors using live fundamentals when available."""
    if not live.fetched:
        return score

    if param_id == "roe_roce" and live.roe is not None:
        if live.roe >= 20:
            return _clamp(max(score, 8.5))
        if live.roe >= 15:
            return _clamp((score + 8.0) / 2)
        if live.roe < 8:
            return _clamp(min(score, 6.5))
    if param_id == "leverage" and live.debt_to_equity is not None:
        de = live.debt_to_equity
        if de <= 0.3:
            return _clamp(max(score, 8.8))
        if de >= 1.5:
            return _clamp(min(score, 6.0))
    if param_id == "cash_generation" and live.free_cashflow_cr is not None:
        if live.free_cashflow_cr > 0:
            return _clamp(max(score, score + 0.2))
        return _clamp(score - 0.4)
    if param_id == "absolute_valuation" and live.pe is not None:
        if live.pe > 80:
            return _clamp(score - 0.8)
        if live.pe > 50:
            return _clamp(score - 0.4)
        if 12 <= live.pe <= 30:
            return _clamp(score + 0.3)
    if param_id in {"rev_growth_quality"} and live.revenue_growth is not None:
        if live.revenue_growth >= 25:
            return _clamp(max(score, 8.8))
        if live.revenue_growth < 0:
            return _clamp(min(score, 5.5))
    return score


def _gate_status_for_param(param_id: str, score: float, hard: bool, gates: list[HardGateResult]) -> GateStatus:
    for g in gates:
        if g.id == param_id:
            return g.status
    if not hard:
        return GateStatus.UNKNOWN
    if score >= 8:
        return GateStatus.PASS
    if score >= 6.5:
        return GateStatus.SOFT_PASS
    return GateStatus.FAIL


def _grade(score: float) -> str:
    # Map 0–10 overall to X/10 display grade
    rounded = int(round(score))
    rounded = max(1, min(10, rounded))
    return f"{rounded}/10"


def _multibagger_probability(score: float, gates: list[HardGateResult], stock: StockProfile) -> str:
    fails = sum(1 for g in gates if g.status == GateStatus.FAIL)
    if score >= 8.6 and fails == 0 and stock.stars >= 4.5:
        return "High"
    if score >= 8.0 and fails <= 1:
        return "Medium-High"
    if score >= 7.2:
        return "Medium"
    return "Speculative"


def _summary(stock: StockProfile, score: float, grade: str, prob: str, gates: list[HardGateResult]) -> str:
    passed = sum(1 for g in gates if g.status in {GateStatus.PASS, GateStatus.SOFT_PASS})
    return (
        f"{stock.name} scores {score:.1f}/10 ({grade}) on the Q10 stress-test with "
        f"{passed}/{len(gates)} research gates cleared and a {prob.lower()} multibagger probability "
        f"over a {stock.growth_runway_yrs} horizon. Theme: {stock.macro_tailwind}."
    )


def stress_test_stock(stock: StockProfile, live: LiveMetrics | None = None) -> StressTestResult:
    live = live or LiveMetrics(fetched=False)
    priors = SCORE_PRIORS.get(stock.symbol, {})
    gates = evaluate_hard_gates(stock)

    category_buckets: dict[ParamCategory, list[ParameterScore]] = {}
    weighted_sum = 0.0
    weight_total = 0.0

    for param in PARAMETERS:
        raw = priors.get(param.id, 7.0)
        score = _blend_with_live(raw, param.id, live)
        score = _clamp(score)
        ps = ParameterScore(
            id=param.id,
            name=param.name,
            category=param.category,
            score=round(score, 2),
            weight=param.weight,
            note="",
            hard_gate=param.hard_gate,
            gate_status=_gate_status_for_param(param.id, score, param.hard_gate, gates),
        )
        category_buckets.setdefault(param.category, []).append(ps)
        weighted_sum += score * param.weight
        weight_total += param.weight

    categories: list[CategoryScore] = []
    for cat, params in category_buckets.items():
        cat_w = sum(p.weight for p in params) or 1.0
        cat_score = sum(p.score * p.weight for p in params) / cat_w
        categories.append(
            CategoryScore(
                category=cat,
                label=CATEGORY_LABELS[cat],
                score=round(cat_score, 2),
                parameter_count=len(params),
                parameters=params,
            )
        )

    overall = weighted_sum / weight_total if weight_total else 0.0
    # Mild penalty for hard-gate failures
    fail_count = sum(1 for g in gates if g.status == GateStatus.FAIL)
    overall = _clamp(overall - 0.25 * fail_count)

    grade = _grade(overall)
    prob = _multibagger_probability(overall, gates, stock)
    passed = sum(1 for g in gates if g.status in {GateStatus.PASS, GateStatus.SOFT_PASS})

    return StressTestResult(
        symbol=stock.symbol,
        name=stock.name,
        theme=stock.theme,
        stars=stock.stars,
        conviction=stock.conviction,
        overall_score=round(overall, 2),
        grade=grade,
        gates_passed=passed,
        gates_total=len(gates),
        hard_gates=gates,
        categories=categories,
        parameter_count=parameter_count(),
        live=live,
        thesis=stock.thesis,
        red_flags=stock.red_flags,
        multibagger_probability=prob,
        summary=_summary(stock, overall, grade, prob, gates),
    )


CRITERIA_SUMMARY = [
    "Strong Q1 FY27 results (Revenue, EBITDA, PAT, Order Book or Guidance)",
    "FII holding >5% or meaningful increase in Q1 FY27",
    "DII holding increasing",
    "Promoter holding >55% (or exceptionally high quality if slightly lower)",
    "Positive management commentary in conference calls",
    "Government policy tailwinds",
    "Strong balance sheet and cash generation",
    "No major governance, accounting or promoter issues",
    "Opportunity to compound over the next 2–5 years",
]

DISCLAIMER = (
    "Educational research aid only — not investment advice. Ownership and results figures "
    "are approximate research snapshots. Always verify NSE/BSE filings, shareholding patterns, "
    "and the latest conference-call transcripts before making decisions. Governance can change."
)
