"""Individual criterion lists + combination screen definitions.

Maps the user mandate into named screens that can be run one-by-one
or as an AND combination.
"""

from __future__ import annotations

from .models import CriterionDef, CriterionId

# User mandate → named screens
CRITERION_DEFS: list[CriterionDef] = [
    CriterionDef(
        id=CriterionId.RESULTS,
        title="Good–Excellent Results",
        short_title="Results",
        description=(
            "Latest quarterly results graded Good / Strong / Excellent with "
            "constructive revenue and PAT growth."
        ),
        gate_ids=["results_revenue", "results_pat"],
        require_all_gates=True,
        sort_hint="results_grade",
    ),
    CriterionDef(
        id=CriterionId.FII_DII,
        title="FII & DII Institutional Support",
        short_title="FII / DII",
        description=(
            "FII holding ≥5% or rising QoQ, and DII holding ≥5% or rising QoQ "
            "(stake increasing or meaningful institutional base)."
        ),
        gate_ids=["fii_presence", "dii_trend"],
        require_all_gates=True,
        sort_hint="institutional",
    ),
    CriterionDef(
        id=CriterionId.PROMOTER,
        title="Promoter Holding >55%",
        short_title="Promoter",
        description="Promoter skin-in-the-game ≥55% (soft pass within 5pp only in core policy themes).",
        gate_ids=["promoter_holding"],
        require_all_gates=True,
        sort_hint="promoter_pct",
    ),
    CriterionDef(
        id=CriterionId.MACRO_POLICY,
        title="Macro & Government Policy Tailwind",
        short_title="Macro / Policy",
        description=(
            "Mapped to high-growth policy themes: defence, power, EMS, specialty chemicals "
            "(plus optional broader themes when policy filter is relaxed)."
        ),
        gate_ids=["policy_alignment"],
        require_all_gates=True,
        sort_hint="theme",
    ),
    CriterionDef(
        id=CriterionId.CON_CALL,
        title="Constructive Future Growth (Con-call Proxy)",
        short_title="Con-call Outlook",
        description=(
            "Positive growth outlook proxy from live results trajectory "
            "(stand-in until conference-call transcript NLP is wired)."
        ),
        gate_ids=["outlook_proxy"],
        require_all_gates=True,
        sort_hint="outlook",
    ),
    CriterionDef(
        id=CriterionId.GOVERNANCE,
        title="Clean Governance / No Major Red Flags",
        short_title="Governance",
        description=(
            "Not on the desk governance denylist and balance-sheet comfort. "
            "Continuous manual monitoring of promoters / management still required."
        ),
        gate_ids=["governance", "balance_sheet"],
        require_all_gates=True,
        sort_hint="governance",
    ),
    CriterionDef(
        id=CriterionId.RUNWAY,
        title="Multi-year Compound Runway",
        short_title="Runway",
        description="Market-cap runway with visible growth — plausible 2–5 year compounder profile.",
        gate_ids=["compound_runway"],
        require_all_gates=True,
        sort_hint="runway",
    ),
]

CRITERION_BY_ID: dict[CriterionId, CriterionDef] = {c.id: c for c in CRITERION_DEFS}

# Default combination = full user mandate (all six research pillars + runway)
COMBINATION_CRITERION_IDS: list[CriterionId] = [
    CriterionId.RESULTS,
    CriterionId.FII_DII,
    CriterionId.PROMOTER,
    CriterionId.MACRO_POLICY,
    CriterionId.CON_CALL,
    CriterionId.GOVERNANCE,
    CriterionId.RUNWAY,
]


def criterion_catalog() -> list[CriterionDef]:
    return list(CRITERION_DEFS)
