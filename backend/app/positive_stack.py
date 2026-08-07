"""Positive research stack: Macro → Government → Sector → Fundamentals → Valuation → Technical.

Returns only sectors where macro + government + sector data are constructively aligned
(Tier-1 and strong Tier-2 with policy support), plus the positive check gates for
fundamentals, valuation and technical entry.
"""

from __future__ import annotations

from typing import Any

from .sectors import (
    CHECKLISTS,
    FUNDAMENTAL_THRESHOLDS,
    GOVERNMENT_POLICIES,
    MACRO_SNAPSHOT,
    SECTORS,
    get_sector,
)


STACK_STEPS = [
    {
        "id": "macro",
        "order": 1,
        "title": "Macroeconomics",
        "short": "Macro",
        "question": "Is the Indian economy / capex cycle supportive for the next 1–3 years?",
    },
    {
        "id": "government",
        "order": 2,
        "title": "Government Priorities",
        "short": "Government",
        "question": "Is this industry getting clear policy / budget support?",
    },
    {
        "id": "sector",
        "order": 3,
        "title": "Future Growth Sectors",
        "short": "Sector",
        "question": "Does the sector have structural demand and high growth probability?",
    },
    {
        "id": "fundamentals",
        "order": 4,
        "title": "Company Fundamentals",
        "short": "Fundamentals",
        "question": "Does the business clear quality, growth and balance-sheet gates?",
    },
    {
        "id": "valuation",
        "order": 5,
        "title": "Valuation",
        "short": "Valuation",
        "question": "Is the price reasonable versus growth (PEG / relative multiples)?",
    },
    {
        "id": "technical",
        "order": 6,
        "title": "Technical Entry",
        "short": "Technical",
        "question": "Is the chart / relative strength offering a usable entry?",
    },
]


# Positive fundamental / valuation / technical gates (what must be TRUE)
POSITIVE_FUNDAMENTALS: list[dict[str, str]] = [
    {
        "gate": "Sales growth",
        "positive": f"≥ {FUNDAMENTAL_THRESHOLDS['sales_growth']['minimum']}% (ideal ≥ {FUNDAMENTAL_THRESHOLDS['sales_growth']['ideal']}%)",
        "why": "Top-line compounding in a growing industry",
    },
    {
        "gate": "Profit / EPS growth",
        "positive": f"Profit ≥ {FUNDAMENTAL_THRESHOLDS['profit_growth']['minimum']}% · EPS ≥ {FUNDAMENTAL_THRESHOLDS['eps_growth']['minimum']}%",
        "why": "Earnings power expanding with or ahead of sales",
    },
    {
        "gate": "ROE / ROCE",
        "positive": f"ROE ≥ {FUNDAMENTAL_THRESHOLDS['roe']['minimum']}% · ROCE ≥ {FUNDAMENTAL_THRESHOLDS['roce']['minimum']}%",
        "why": "Capital is earning attractive returns",
    },
    {
        "gate": "Margins",
        "positive": "Operating & net margins stable or rising",
        "why": "Pricing power / operating leverage intact",
    },
    {
        "gate": "Cash flow",
        "positive": "Operating cash flow positive (multi-year); FCF constructive",
        "why": "Profits converting to cash — not just accruals",
    },
    {
        "gate": "Debt",
        "positive": f"D/E ideally < {FUNDAMENTAL_THRESHOLDS['debt_equity']['ideal']} (good < {FUNDAMENTAL_THRESHOLDS['debt_equity']['good']})",
        "why": "Balance sheet can fund growth without distress",
    },
    {
        "gate": "Promoter / governance",
        "positive": "Promoter holding healthy; pledge ≈ 0; no serial dilution",
        "why": "Alignment and clean capital structure",
    },
]

POSITIVE_VALUATION: list[dict[str, str]] = [
    {
        "gate": "PEG discipline",
        "positive": f"PEG ideally < {FUNDAMENTAL_THRESHOLDS['peg']['ideal']} (good < {FUNDAMENTAL_THRESHOLDS['peg']['good']})",
        "why": "Growth not fully exhausted by the multiple",
    },
    {
        "gate": "Relative PE / EV-EBITDA",
        "positive": "At or below industry / own historical band unless growth clearly accelerates",
        "why": "Avoid paying any price for a great story",
    },
    {
        "gate": "Price to book (financials)",
        "positive": "PB vs ROE peers for banks / NBFCs / insurance",
        "why": "Correct yardstick for leverage businesses",
    },
]

POSITIVE_TECHNICAL: list[dict[str, str]] = [
    {
        "gate": "Trend",
        "positive": "Price above 50 DMA and 200 DMA (especially for swings)",
        "why": "Aligns entries with institutional trend following",
    },
    {
        "gate": "Relative strength",
        "positive": "Outperforming Nifty / sector peers",
        "why": "Capital is flowing into the name",
    },
    {
        "gate": "Setup",
        "positive": "Breakout from multi-month base OR constructive pullback from highs",
        "why": "Defined risk; avoid chasing fully extended moves",
    },
    {
        "gate": "Volume",
        "positive": "Volume expansion on breakouts / accumulation days",
        "why": "Confirms participation, not a thin spike",
    },
    {
        "gate": "Sector momentum",
        "positive": "Parent sector also in uptrend / leadership group",
        "why": "Stock + sector alignment raises hit rate",
    },
]


def _policy_map() -> dict[str, dict[str, Any]]:
    return {p["id"]: p for p in GOVERNMENT_POLICIES}


def _is_positive_sector(sector: dict[str, Any]) -> bool:
    """Tier-1 always; Tier-2 only if it has ≥1 government policy link."""
    if sector.get("tier") == 1:
        return True
    if sector.get("tier") == 2 and len(sector.get("policies") or []) >= 1:
        return True
    return False


def _sector_stack_card(sector: dict[str, Any]) -> dict[str, Any]:
    pmap = _policy_map()
    linked = [pmap[pid] for pid in sector.get("policies", []) if pid in pmap]
    return {
        "id": sector["id"],
        "name": sector["name"],
        "tier": sector["tier"],
        "growth_probability": sector["growth_probability"],
        "horizon": sector["horizon"],
        "why_positive": sector["why"],
        "drivers": sector["drivers"],
        "validations": sector["validation"],
        "risks_to_watch": sector["risks"],
        "example_symbols": sector["example_symbols"],
        "linked_policies": linked,
        "stack_status": {
            "macro": "positive",
            "government": "positive" if linked else "neutral",
            "sector": "positive",
            "fundamentals": "screen_required",
            "valuation": "screen_required",
            "technical": "timing_required",
        },
        "next_actions": [
            "Screen example symbols / industry peers on Buy & Hold or Multibagger",
            "Confirm fundamentals gates (growth, ROE/ROCE, cash, debt)",
            "Check PEG / peer multiples before buying",
            "Use technicals only for entry timing — not for thesis",
        ],
    }


def build_positive_stack() -> dict[str, Any]:
    positive_sectors = [_sector_stack_card(s) for s in SECTORS if _is_positive_sector(s)]
    positive_sectors.sort(key=lambda s: (s["tier"], -s["growth_probability"], s["name"]))

    # Policies that appear on at least one positive sector
    used_policy_ids: set[str] = set()
    for s in positive_sectors:
        for p in s["linked_policies"]:
            used_policy_ids.add(p["id"])
    positive_policies = [p for p in GOVERNMENT_POLICIES if p["id"] in used_policy_ids]

    return {
        "title": "Positive Research Stack",
        "subtitle": "Macro → Government → Sector → Fundamentals → Valuation → Technical",
        "horizon": MACRO_SNAPSHOT["horizon"],
        "thesis": MACRO_SNAPSHOT["thesis"],
        "rule": (
            "Only sectors with constructive macro + government + sector data are listed. "
            "Fundamentals, valuation and technicals must still clear company-level gates "
            "before any buy."
        ),
        "steps": STACK_STEPS,
        "layers": {
            "macro": {
                "status": "positive",
                "headline": "Indian macro / capex backdrop supports industrial & digital themes",
                "points": MACRO_SNAPSHOT["macro_points"],
                "warning": MACRO_SNAPSHOT["warning"],
            },
            "government": {
                "status": "positive",
                "headline": "Active policy stack behind the shortlisted sectors",
                "policies": positive_policies,
                "checklist": CHECKLISTS["government"]["items"],
            },
            "sector": {
                "status": "positive",
                "headline": f"{len(positive_sectors)} sectors clear the positive macro + policy filter",
                "count": len(positive_sectors),
                "tier1_count": sum(1 for s in positive_sectors if s["tier"] == 1),
                "tier2_count": sum(1 for s in positive_sectors if s["tier"] == 2),
                "sectors": positive_sectors,
            },
            "fundamentals": {
                "status": "gates",
                "headline": "Company must still clear these positive fundamental gates",
                "gates": POSITIVE_FUNDAMENTALS,
                "buy_hold_checklist": CHECKLISTS["buy_hold"]["items"],
                "multibagger_checklist": CHECKLISTS["multibagger"]["items"],
            },
            "valuation": {
                "status": "gates",
                "headline": "Never buy a great company at any price — require valuation discipline",
                "gates": POSITIVE_VALUATION,
            },
            "technical": {
                "status": "gates",
                "headline": "Use technicals for entry timing after the thesis is solid",
                "gates": POSITIVE_TECHNICAL,
                "swing_checklist": CHECKLISTS["swing"]["items"],
            },
        },
        "decision_flow": [
            "Confirm macro point still intact (capex / policy cycle)",
            "Confirm sector still has government + demand tailwind",
            "Pick industry leaders / best balance sheets inside the sector",
            "Pass fundamental quality gates",
            "Pass valuation (PEG / peers)",
            "Wait for technical confirmation → then size the position",
        ],
        "disclaimer": (
            "Educational research stack only — not investment advice. "
            "Sector positivity raises odds; it does not guarantee returns."
        ),
    }


def positive_sector_ids() -> list[str]:
    return [s["id"] for s in SECTORS if _is_positive_sector(s)]


def get_positive_sector_detail(sector_id: str) -> dict[str, Any] | None:
    sector = get_sector(sector_id)
    if sector is None or not _is_positive_sector(sector):
        return None
    return _sector_stack_card(sector)
