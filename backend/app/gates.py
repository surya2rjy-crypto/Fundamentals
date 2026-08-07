"""Live hard-gate evaluation for the Q10 mandate."""

from __future__ import annotations

from .models import GateStatus, HardGateResult, LiveStock
from .universe import FINANCIAL_SECTORS, RED_FLAG_SYMBOLS

# Core structural themes with strong government / macro policy support
CORE_POLICY_THEMES = {
    "defence",
    "power",
    "ems",
    "specialty_chem",
}


def evaluate_gates(
    stock: LiveStock,
    *,
    min_promoter: float = 55.0,
    min_fii: float = 5.0,
    min_dii: float = 5.0,
    policy_themes_only: bool = True,
) -> list[HardGateResult]:
    gates: list[HardGateResult] = []

    # 1) Results — revenue
    rev = stock.revenue_growth_yoy
    if rev is not None and rev >= 15:
        gates.append(
            HardGateResult(
                id="results_revenue",
                label="Strong recent revenue growth",
                status=GateStatus.PASS,
                value=f"{rev:.1f}% YoY ({stock.latest_quarter or 'latest'})",
                requirement="Revenue YoY ≥ 15% (or Strong/Excellent grade)",
            )
        )
    elif rev is not None and rev >= 8 and stock.results_grade in {"Strong", "Excellent", "Good"}:
        gates.append(
            HardGateResult(
                id="results_revenue",
                label="Strong recent revenue growth",
                status=GateStatus.SOFT_PASS,
                value=f"{rev:.1f}% YoY · {stock.results_grade}",
                requirement="Revenue YoY ≥ 15% (or Strong/Excellent grade)",
            )
        )
    elif stock.results_grade in {"Excellent", "Strong"}:
        gates.append(
            HardGateResult(
                id="results_revenue",
                label="Strong recent revenue growth",
                status=GateStatus.SOFT_PASS,
                value=stock.results_grade,
                requirement="Revenue YoY ≥ 15% (or Strong/Excellent grade)",
            )
        )
    elif rev is None:
        gates.append(
            HardGateResult(
                id="results_revenue",
                label="Strong recent revenue growth",
                status=GateStatus.UNKNOWN,
                value="n/a",
                requirement="Revenue YoY ≥ 15% (or Strong/Excellent grade)",
                detail="Missing quarterly sales series",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="results_revenue",
                label="Strong recent revenue growth",
                status=GateStatus.FAIL,
                value=f"{rev:.1f}% YoY",
                requirement="Revenue YoY ≥ 15% (or Strong/Excellent grade)",
            )
        )

    # 2) PAT / earnings
    pat = stock.pat_growth_yoy
    if pat is not None and pat >= 12:
        status = GateStatus.PASS
        value = f"{pat:.1f}% YoY"
    elif pat is not None and pat >= 0 and stock.results_grade in {"Strong", "Excellent"}:
        status = GateStatus.SOFT_PASS
        value = f"{pat:.1f}% YoY · {stock.results_grade}"
    elif pat is None:
        status = GateStatus.UNKNOWN
        value = "n/a"
    else:
        status = GateStatus.FAIL
        value = f"{pat:.1f}% YoY"
    gates.append(
        HardGateResult(
            id="results_pat",
            label="PAT / earnings growth quality",
            status=status,
            value=value,
            requirement="PAT YoY ≥ 12% or Strong+ grade with non-negative PAT growth",
        )
    )

    # 3) Promoter >55%
    prom = stock.promoter_pct
    if prom is not None and prom >= min_promoter:
        gates.append(
            HardGateResult(
                id="promoter_holding",
                label=f"Promoter holding ≥ {min_promoter:.0f}%",
                status=GateStatus.PASS,
                value=f"{prom:.2f}%",
                requirement=f"≥ {min_promoter:.0f}%",
                detail=f"As of {stock.shareholding_as_of or 'latest filing'}",
            )
        )
    elif prom is not None and prom >= min_promoter - 5 and stock.theme.value in CORE_POLICY_THEMES:
        gates.append(
            HardGateResult(
                id="promoter_holding",
                label=f"Promoter holding ≥ {min_promoter:.0f}%",
                status=GateStatus.SOFT_PASS,
                value=f"{prom:.2f}%",
                requirement=f"≥ {min_promoter:.0f}%",
                detail="Within 5pp of gate and in core policy theme",
            )
        )
    elif prom is None:
        gates.append(
            HardGateResult(
                id="promoter_holding",
                label=f"Promoter holding ≥ {min_promoter:.0f}%",
                status=GateStatus.UNKNOWN,
                value="n/a",
                requirement=f"≥ {min_promoter:.0f}%",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="promoter_holding",
                label=f"Promoter holding ≥ {min_promoter:.0f}%",
                status=GateStatus.FAIL,
                value=f"{prom:.2f}%",
                requirement=f"≥ {min_promoter:.0f}%",
            )
        )

    # 4) FII >5% OR meaningful increase
    fii = stock.fii_pct
    fii_chg = stock.fii_change_qoq
    if (fii is not None and fii >= min_fii) or (fii_chg is not None and fii_chg >= 0.5):
        gates.append(
            HardGateResult(
                id="fii_presence",
                label=f"FII ≥ {min_fii:.0f}% or meaningful increase",
                status=GateStatus.PASS,
                value=(
                    f"{fii:.2f}%"
                    + (f" (Δ {fii_chg:+.2f}pp)" if fii_chg is not None else "")
                ),
                requirement=f"FII ≥ {min_fii:.0f}% OR QoQ increase ≥ 0.5pp",
            )
        )
    elif fii is not None and fii >= min_fii - 1.5 and fii_chg is not None and fii_chg > 0:
        gates.append(
            HardGateResult(
                id="fii_presence",
                label=f"FII ≥ {min_fii:.0f}% or meaningful increase",
                status=GateStatus.SOFT_PASS,
                value=f"{fii:.2f}% (Δ {fii_chg:+.2f}pp)",
                requirement=f"FII ≥ {min_fii:.0f}% OR QoQ increase ≥ 0.5pp",
            )
        )
    elif fii is None and fii_chg is None:
        gates.append(
            HardGateResult(
                id="fii_presence",
                label=f"FII ≥ {min_fii:.0f}% or meaningful increase",
                status=GateStatus.UNKNOWN,
                value="n/a",
                requirement=f"FII ≥ {min_fii:.0f}% OR QoQ increase ≥ 0.5pp",
                detail=(
                    f"Yahoo institutions {stock.institution_pct_yahoo:.1f}%"
                    if stock.institution_pct_yahoo is not None
                    else "No FII series"
                ),
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="fii_presence",
                label=f"FII ≥ {min_fii:.0f}% or meaningful increase",
                status=GateStatus.FAIL,
                value=(
                    f"{fii:.2f}%"
                    if fii is not None
                    else "n/a"
                )
                + (f" (Δ {fii_chg:+.2f}pp)" if fii_chg is not None else ""),
                requirement=f"FII ≥ {min_fii:.0f}% OR QoQ increase ≥ 0.5pp",
            )
        )

    # 5) DII ≥5% OR increasing (matches "stake increasing or >5% holding")
    dii = stock.dii_pct
    dii_chg = stock.dii_change_qoq
    if (dii is not None and dii >= min_dii) or (dii_chg is not None and dii_chg > 0):
        gates.append(
            HardGateResult(
                id="dii_trend",
                label=f"DII ≥ {min_dii:.0f}% or increasing",
                status=GateStatus.PASS,
                value=(
                    (f"{dii:.2f}%" if dii is not None else "n/a")
                    + (f" (Δ {dii_chg:+.2f}pp)" if dii_chg is not None else "")
                ),
                requirement=f"DII ≥ {min_dii:.0f}% OR QoQ change > 0",
            )
        )
    elif dii is not None and dii >= min_dii - 1.5 and dii_chg is not None and dii_chg == 0:
        gates.append(
            HardGateResult(
                id="dii_trend",
                label=f"DII ≥ {min_dii:.0f}% or increasing",
                status=GateStatus.SOFT_PASS,
                value=f"{dii:.2f}% flat QoQ",
                requirement=f"DII ≥ {min_dii:.0f}% OR QoQ change > 0",
                detail="Near-threshold stable DII base",
            )
        )
    elif dii is None and dii_chg is None:
        gates.append(
            HardGateResult(
                id="dii_trend",
                label=f"DII ≥ {min_dii:.0f}% or increasing",
                status=GateStatus.UNKNOWN,
                value="n/a",
                requirement=f"DII ≥ {min_dii:.0f}% OR QoQ change > 0",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="dii_trend",
                label=f"DII ≥ {min_dii:.0f}% or increasing",
                status=GateStatus.FAIL,
                value=(
                    (f"{dii:.2f}%" if dii is not None else "n/a")
                    + (f" (Δ {dii_chg:+.2f}pp)" if dii_chg is not None else "")
                ),
                requirement=f"DII ≥ {min_dii:.0f}% OR QoQ change > 0",
            )
        )

    # 6) Policy tailwind
    if stock.theme.value in CORE_POLICY_THEMES:
        gates.append(
            HardGateResult(
                id="policy_alignment",
                label="Government / macro policy tailwind",
                status=GateStatus.PASS,
                value=f"{stock.theme.value} · {stock.sector}",
                requirement="Mapped to defence / power / EMS / specialty chem (or disabled)",
            )
        )
    elif not policy_themes_only:
        gates.append(
            HardGateResult(
                id="policy_alignment",
                label="Government / macro policy tailwind",
                status=GateStatus.SOFT_PASS,
                value=f"{stock.theme.value} · {stock.sector}",
                requirement="Mapped to defence / power / EMS / specialty chem (or disabled)",
                detail="Policy filter relaxed for this run",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="policy_alignment",
                label="Government / macro policy tailwind",
                status=GateStatus.FAIL,
                value=f"{stock.theme.value} · {stock.sector}",
                requirement="Mapped to defence / power / EMS / specialty chem (or disabled)",
            )
        )

    # 7) Balance sheet / cash
    if stock.sector in FINANCIAL_SECTORS:
        gates.append(
            HardGateResult(
                id="balance_sheet",
                label="Balance sheet & cash comfort",
                status=GateStatus.SOFT_PASS,
                value="Financials — D/E not comparable",
                requirement="Non-financial D/E ≤ 1.5; prefer non-negative FCF",
            )
        )
    else:
        de = stock.debt_to_equity
        fcf = stock.free_cashflow_cr
        if de is not None and de <= 1.0 and (fcf is None or fcf >= 0):
            status = GateStatus.PASS
            value = f"D/E {de:.2f}" + (f" · FCF ₹{fcf:.0f} Cr" if fcf is not None else "")
        elif de is not None and de <= 1.5:
            status = GateStatus.SOFT_PASS
            value = f"D/E {de:.2f}" + (f" · FCF ₹{fcf:.0f} Cr" if fcf is not None else "")
        elif de is None and fcf is not None and fcf >= 0:
            status = GateStatus.SOFT_PASS
            value = f"FCF ₹{fcf:.0f} Cr · D/E n/a"
        elif de is None:
            status = GateStatus.UNKNOWN
            value = "n/a"
        else:
            status = GateStatus.FAIL
            value = f"D/E {de:.2f}" + (f" · FCF ₹{fcf:.0f} Cr" if fcf is not None else "")
        gates.append(
            HardGateResult(
                id="balance_sheet",
                label="Balance sheet & cash comfort",
                status=status,
                value=value,
                requirement="Non-financial D/E ≤ 1.5; prefer non-negative FCF",
            )
        )

    # 8) Governance denylist
    if stock.symbol in RED_FLAG_SYMBOLS:
        gates.append(
            HardGateResult(
                id="governance",
                label="No major governance red flags (desk denylist)",
                status=GateStatus.FAIL,
                value="On denylist",
                requirement="Symbol not on maintained controversy denylist",
                detail="Manual continuous monitoring still required",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="governance",
                label="No major governance red flags (desk denylist)",
                status=GateStatus.PASS,
                value="Not on denylist",
                requirement="Symbol not on maintained controversy denylist",
                detail="Auto-check only — verify filings / news continuously",
                live=False,
            )
        )

    # 9) Conference-call / outlook proxy from live results trajectory
    if (
        (stock.revenue_growth_yoy or 0) >= 12
        and (stock.pat_growth_yoy is None or stock.pat_growth_yoy >= 0)
        and stock.results_grade in {"Excellent", "Strong", "Good"}
    ):
        gates.append(
            HardGateResult(
                id="outlook_proxy",
                label="Constructive growth outlook (results proxy)",
                status=GateStatus.PASS,
                value=f"{stock.results_grade} · live quarterly trajectory",
                requirement="Positive growth trajectory as proxy until con-call NLP is wired",
                detail="Not a transcript parse — refresh may change this",
                live=False,
            )
        )
    elif stock.results_grade in {"Excellent", "Strong"}:
        gates.append(
            HardGateResult(
                id="outlook_proxy",
                label="Constructive growth outlook (results proxy)",
                status=GateStatus.SOFT_PASS,
                value=stock.results_grade,
                requirement="Positive growth trajectory as proxy until con-call NLP is wired",
                live=False,
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="outlook_proxy",
                label="Constructive growth outlook (results proxy)",
                status=GateStatus.FAIL if stock.results_grade != "Unknown" else GateStatus.UNKNOWN,
                value=stock.results_grade,
                requirement="Positive growth trajectory as proxy until con-call NLP is wired",
                live=False,
            )
        )

    # 10) Compound runway — mcap not mega + growth present
    mcap = stock.market_cap_cr
    growth = max(
        [g for g in (stock.revenue_growth_yoy, stock.pat_growth_yoy) if g is not None] or [None]
    )
    if mcap is not None and mcap <= 150000 and growth is not None and growth >= 10:
        gates.append(
            HardGateResult(
                id="compound_runway",
                label="2–5Y compound runway plausible",
                status=GateStatus.PASS,
                value=f"MCap ₹{mcap:,.0f} Cr · growth {growth:.1f}%",
                requirement="Not an exhausted mega-cap and growth still visible",
            )
        )
    elif mcap is not None and mcap > 150000:
        gates.append(
            HardGateResult(
                id="compound_runway",
                label="2–5Y compound runway plausible",
                status=GateStatus.SOFT_PASS,
                value=f"Large MCap ₹{mcap:,.0f} Cr",
                requirement="Not an exhausted mega-cap and growth still visible",
                detail="Quality compounder possible; classic multibagger less likely",
            )
        )
    elif growth is None:
        gates.append(
            HardGateResult(
                id="compound_runway",
                label="2–5Y compound runway plausible",
                status=GateStatus.UNKNOWN,
                value="n/a",
                requirement="Not an exhausted mega-cap and growth still visible",
            )
        )
    else:
        gates.append(
            HardGateResult(
                id="compound_runway",
                label="2–5Y compound runway plausible",
                status=GateStatus.FAIL,
                value=f"MCap {mcap} · growth {growth}",
                requirement="Not an exhausted mega-cap and growth still visible",
            )
        )

    return gates


def _ok_statuses(*, allow_soft: bool = True) -> set[GateStatus]:
    ok = {GateStatus.PASS}
    if allow_soft:
        ok.add(GateStatus.SOFT_PASS)
    return ok


def gates_ok(
    gates: list[HardGateResult],
    *,
    require_all: bool = True,
    allow_soft: bool = True,
) -> bool:
    ok_statuses = _ok_statuses(allow_soft=allow_soft)
    if not require_all:
        # must pass ownership trio at least
        critical = {"promoter_holding", "fii_presence", "dii_trend", "results_revenue"}
        for g in gates:
            if g.id in critical and g.status not in ok_statuses:
                return False
        return True
    return all(g.status in ok_statuses for g in gates)


def selected_gates_ok(
    gates: list[HardGateResult],
    gate_ids: list[str],
    *,
    require_all: bool = True,
    allow_soft: bool = True,
) -> bool:
    """Pass if the named gate subset clears (for individual criterion lists)."""
    ok_statuses = _ok_statuses(allow_soft=allow_soft)
    wanted = [g for g in gates if g.id in gate_ids]
    if not wanted:
        return False
    if require_all:
        # every requested gate id must be present and ok
        present = {g.id for g in wanted}
        if not all(gid in present for gid in gate_ids):
            return False
        return all(g.status in ok_statuses for g in wanted)
    return any(g.status in ok_statuses for g in wanted)
