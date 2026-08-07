"""Fifty-plus stress-test parameters for Q10 Multibagger Desk."""

from __future__ import annotations

from .models import ParamCategory, ParameterDef

CATEGORY_LABELS: dict[ParamCategory, str] = {
    ParamCategory.RESULTS: "Quarterly Results",
    ParamCategory.OWNERSHIP: "Ownership & Institutions",
    ParamCategory.MACRO: "Macro & Policy Tailwinds",
    ParamCategory.MANAGEMENT: "Management & Conference Calls",
    ParamCategory.GOVERNANCE: "Governance & Red Flags",
    ParamCategory.BALANCE_SHEET: "Balance Sheet & Cash",
    ParamCategory.QUALITY: "Business Quality",
    ParamCategory.GROWTH_RUNWAY: "Growth Runway",
    ParamCategory.VALUATION: "Valuation Discipline",
    ParamCategory.MOAT: "Competitive Moat",
    ParamCategory.MULTIBAGGER: "Multibagger Probability",
}

# Hard research gates matching the user's mandate
HARD_GATE_IDS = {
    "rev_growth_quality",
    "pat_quality",
    "promoter_holding",
    "fii_presence",
    "dii_trend",
    "governance_clean",
    "no_major_red_flags",
    "policy_alignment",
    "con_call_positive",
    "compound_horizon",
}

PARAMETERS: list[ParameterDef] = [
    # —— Results (8) ——
    ParameterDef(
        id="rev_growth_quality",
        name="Revenue growth quality (Q1 FY27)",
        category=ParamCategory.RESULTS,
        description="YoY revenue growth strength and consistency vs peers",
        weight=1.4,
        hard_gate=True,
    ),
    ParameterDef(
        id="ebitda_quality",
        name="EBITDA growth & margin",
        category=ParamCategory.RESULTS,
        description="Operating leverage and margin trajectory",
        weight=1.3,
    ),
    ParameterDef(
        id="pat_quality",
        name="PAT growth quality",
        category=ParamCategory.RESULTS,
        description="Bottom-line growth without one-offs dominating",
        weight=1.4,
        hard_gate=True,
    ),
    ParameterDef(
        id="order_book",
        name="Order book / backlog visibility",
        category=ParamCategory.RESULTS,
        description="Executable order book or volume visibility",
        weight=1.2,
    ),
    ParameterDef(
        id="guidance_strength",
        name="Guidance strength",
        category=ParamCategory.RESULTS,
        description="Management guidance credibility for FY27–FY28",
        weight=1.2,
    ),
    ParameterDef(
        id="results_beat",
        name="Results vs estimates / grade",
        category=ParamCategory.RESULTS,
        description="Excellent / Strong / Good classification of latest quarter",
        weight=1.1,
    ),
    ParameterDef(
        id="operating_leverage",
        name="Operating leverage evidence",
        category=ParamCategory.RESULTS,
        description="EBITDA/PAT growing faster than revenue where expected",
        weight=1.0,
    ),
    ParameterDef(
        id="working_capital_discipline",
        name="Working-capital discipline in results",
        category=ParamCategory.RESULTS,
        description="Receivables/inventory not blowing up with growth",
        weight=1.0,
    ),
    # —— Ownership (7) ——
    ParameterDef(
        id="promoter_holding",
        name="Promoter holding >55%",
        category=ParamCategory.OWNERSHIP,
        description="Skin in the game; prefer ≥55% (soft pass if exceptional quality slightly below)",
        weight=1.5,
        hard_gate=True,
    ),
    ParameterDef(
        id="fii_presence",
        name="FII holding >5% or meaningful increase",
        category=ParamCategory.OWNERSHIP,
        description="Foreign institutional ownership base or Q1 FY27 increase",
        weight=1.4,
        hard_gate=True,
    ),
    ParameterDef(
        id="dii_trend",
        name="DII ≥5% or increasing",
        category=ParamCategory.OWNERSHIP,
        description="Domestic institutions ≥5% holding OR accumulating QoQ",
        weight=1.4,
        hard_gate=True,
    ),
    ParameterDef(
        id="promoter_trend",
        name="Promoter stake trend",
        category=ParamCategory.OWNERSHIP,
        description="Stable or increasing promoter holding preferred",
        weight=1.1,
    ),
    ParameterDef(
        id="institutional_quality",
        name="Institutional ownership quality",
        category=ParamCategory.OWNERSHIP,
        description="Credible long-only / mutual fund presence",
        weight=1.0,
    ),
    ParameterDef(
        id="promoter_pledge",
        name="Low / nil promoter pledge",
        category=ParamCategory.OWNERSHIP,
        description="Pledge risk should be negligible",
        weight=1.3,
    ),
    ParameterDef(
        id="ownership_alignment",
        name="Ownership–growth alignment",
        category=ParamCategory.OWNERSHIP,
        description="Institutions and promoters aligned with multi-year growth",
        weight=1.0,
    ),
    # —— Macro / Policy (5) ——
    ParameterDef(
        id="policy_alignment",
        name="Government policy tailwind",
        category=ParamCategory.MACRO,
        description="Direct beneficiary of Union Budget / PLI / sector schemes",
        weight=1.5,
        hard_gate=True,
    ),
    ParameterDef(
        id="capex_cycle",
        name="India capex / infra cycle fit",
        category=ParamCategory.MACRO,
        description="Exposure to transmission, defence, EMS, renewables, etc.",
        weight=1.3,
    ),
    ParameterDef(
        id="import_substitution",
        name="Import substitution / Make in India",
        category=ParamCategory.MACRO,
        description="Domestic manufacturing substitution opportunity",
        weight=1.2,
    ),
    ParameterDef(
        id="export_china_plus_one",
        name="Export / China+1 optionality",
        category=ParamCategory.MACRO,
        description="Global supply-chain diversification beneficiary",
        weight=1.0,
    ),
    ParameterDef(
        id="theme_durability",
        name="Theme durability (2–5Y)",
        category=ParamCategory.MACRO,
        description="Structural theme not a one-budget fad",
        weight=1.2,
    ),
    # —— Management & Con calls (5) ——
    ParameterDef(
        id="con_call_positive",
        name="Positive conference-call outlook",
        category=ParamCategory.MANAGEMENT,
        description="Clear, constructive forward commentary in latest con call",
        weight=1.5,
        hard_gate=True,
    ),
    ParameterDef(
        id="management_credibility",
        name="Management credibility track record",
        category=ParamCategory.MANAGEMENT,
        description="History of meeting guidance and capital discipline",
        weight=1.3,
    ),
    ParameterDef(
        id="capital_allocation",
        name="Capital allocation quality",
        category=ParamCategory.MANAGEMENT,
        description="Reinvestment, M&A, dividends, and dilution discipline",
        weight=1.2,
    ),
    ParameterDef(
        id="execution_capability",
        name="Execution / capacity ramp capability",
        category=ParamCategory.MANAGEMENT,
        description="Ability to convert orders and expand capacity on time",
        weight=1.2,
    ),
    ParameterDef(
        id="communication_transparency",
        name="Communication transparency",
        category=ParamCategory.MANAGEMENT,
        description="Clear disclosures; answers hard questions in calls",
        weight=1.0,
    ),
    # —— Governance (5) ——
    ParameterDef(
        id="governance_clean",
        name="Clean governance reputation",
        category=ParamCategory.GOVERNANCE,
        description="No major recent fraud, SEBI, or accounting controversies",
        weight=1.6,
        hard_gate=True,
    ),
    ParameterDef(
        id="no_major_red_flags",
        name="No major red flags",
        category=ParamCategory.GOVERNANCE,
        description="No unresolved auditor, related-party, or promoter integrity issues",
        weight=1.6,
        hard_gate=True,
    ),
    ParameterDef(
        id="related_party",
        name="Related-party transaction discipline",
        category=ParamCategory.GOVERNANCE,
        description="RPT volume and pricing appear ordinary-course",
        weight=1.1,
    ),
    ParameterDef(
        id="board_independence",
        name="Board / audit quality signal",
        category=ParamCategory.GOVERNANCE,
        description="Independent directors and audit committee effectiveness proxy",
        weight=1.0,
    ),
    ParameterDef(
        id="disclosure_quality",
        name="Disclosure quality",
        category=ParamCategory.GOVERNANCE,
        description="Segment, order-book, and cash-flow disclosures are usable",
        weight=1.0,
    ),
    # —— Balance sheet (5) ——
    ParameterDef(
        id="leverage",
        name="Leverage (D/E) comfort",
        category=ParamCategory.BALANCE_SHEET,
        description="Conservative or well-covered debt for growth stage",
        weight=1.3,
    ),
    ParameterDef(
        id="cash_generation",
        name="Cash generation / FCF bias",
        category=ParamCategory.BALANCE_SHEET,
        description="Operating cash and free cash flow trajectory",
        weight=1.4,
    ),
    ParameterDef(
        id="interest_coverage",
        name="Interest coverage strength",
        category=ParamCategory.BALANCE_SHEET,
        description="Earnings comfortably cover interest",
        weight=1.1,
    ),
    ParameterDef(
        id="liquidity_buffer",
        name="Liquidity & cash buffer",
        category=ParamCategory.BALANCE_SHEET,
        description="Cash + undrawn lines vs near-term obligations",
        weight=1.0,
    ),
    ParameterDef(
        id="capex_funding",
        name="Capex funding sustainability",
        category=ParamCategory.BALANCE_SHEET,
        description="Growth capex funded without reckless dilution/debt",
        weight=1.1,
    ),
    # —— Quality (5) ——
    ParameterDef(
        id="roe_roce",
        name="ROE / ROCE quality",
        category=ParamCategory.QUALITY,
        description="Returns on capital supportive of compounding",
        weight=1.3,
    ),
    ParameterDef(
        id="margin_structure",
        name="Margin structure",
        category=ParamCategory.QUALITY,
        description="Gross/EBITDA margins competitive and durable",
        weight=1.2,
    ),
    ParameterDef(
        id="earnings_quality",
        name="Earnings quality",
        category=ParamCategory.QUALITY,
        description="Cash conversion and low dependence on other income",
        weight=1.2,
    ),
    ParameterDef(
        id="cycle_resilience",
        name="Cycle resilience",
        category=ParamCategory.QUALITY,
        description="Business can endure a down-cycle without permanent impairment",
        weight=1.0,
    ),
    ParameterDef(
        id="customer_diversification",
        name="Customer / product diversification",
        category=ParamCategory.QUALITY,
        description="Not overly dependent on a single customer or SKU",
        weight=1.0,
    ),
    # —— Growth runway (5) ——
    ParameterDef(
        id="tam_runway",
        name="TAM / addressable market runway",
        category=ParamCategory.GROWTH_RUNWAY,
        description="Large and expanding addressable market in India / exports",
        weight=1.3,
    ),
    ParameterDef(
        id="capacity_expansion",
        name="Capacity / capability expansion pipeline",
        category=ParamCategory.GROWTH_RUNWAY,
        description="Visible brownfield/greenfield or technology ramp",
        weight=1.2,
    ),
    ParameterDef(
        id="product_mix_upgrade",
        name="Product-mix / value-chain upgrade",
        category=ParamCategory.GROWTH_RUNWAY,
        description="Moving up value chain (e.g. cables→EHV, EMS→ODM, chem→battery)",
        weight=1.2,
    ),
    ParameterDef(
        id="export_scaling",
        name="Export / new geography scaling",
        category=ParamCategory.GROWTH_RUNWAY,
        description="Credible path to geographic diversification",
        weight=1.0,
    ),
    ParameterDef(
        id="compound_horizon",
        name="2–5 year compound opportunity",
        category=ParamCategory.GROWTH_RUNWAY,
        description="Earnings power can materially re-rate over 2–5 years",
        weight=1.5,
        hard_gate=True,
    ),
    # —— Valuation (4) ——
    ParameterDef(
        id="absolute_valuation",
        name="Absolute valuation sanity",
        category=ParamCategory.VALUATION,
        description="PE / EV-EBITDA not requiring impossible perfection",
        weight=1.2,
    ),
    ParameterDef(
        id="growth_adjusted_value",
        name="Growth-adjusted valuation (PEG lens)",
        category=ParamCategory.VALUATION,
        description="Price vs expected earnings CAGR is workable",
        weight=1.2,
    ),
    ParameterDef(
        id="peer_relative",
        name="Peer-relative valuation",
        category=ParamCategory.VALUATION,
        description="Not extreme outlier vs quality peers without justification",
        weight=1.0,
    ),
    ParameterDef(
        id="downside_buffer",
        name="Downside buffer vs thesis break",
        category=ParamCategory.VALUATION,
        description="Room for error if growth slips one year",
        weight=1.0,
    ),
    # —— Moat (4) ——
    ParameterDef(
        id="entry_barriers",
        name="Entry barriers / approvals",
        category=ParamCategory.MOAT,
        description="Certifications, qualifications, tech, or scale barriers",
        weight=1.2,
    ),
    ParameterDef(
        id="switching_costs",
        name="Customer switching costs",
        category=ParamCategory.MOAT,
        description="Qualification cycles, relationships, or platform lock-in",
        weight=1.1,
    ),
    ParameterDef(
        id="cost_scale_advantage",
        name="Cost / scale advantage",
        category=ParamCategory.MOAT,
        description="Manufacturing scale, localisation, or process IP",
        weight=1.1,
    ),
    ParameterDef(
        id="brand_trust",
        name="Brand / trust capital",
        category=ParamCategory.MOAT,
        description="OEM / government / utility trust that wins repeat orders",
        weight=1.0,
    ),
    # —— Multibagger probability (4) ——
    ParameterDef(
        id="mcap_runway",
        name="Market-cap runway",
        category=ParamCategory.MULTIBAGGER,
        description="Enough room to re-rate / grow into larger size cohort",
        weight=1.3,
    ),
    ParameterDef(
        id="earnings_power_upside",
        name="Earnings-power upside (2–5× path)",
        category=ParamCategory.MULTIBAGGER,
        description="Plausible path to multi-fold earnings over cycle",
        weight=1.4,
    ),
    ParameterDef(
        id="execution_probability",
        name="Execution probability",
        category=ParamCategory.MULTIBAGGER,
        description="Likelihood management delivers the growth path",
        weight=1.3,
    ),
    ParameterDef(
        id="asymmetric_payoff",
        name="Asymmetric payoff vs risk",
        category=ParamCategory.MULTIBAGGER,
        description="Upside scenarios outweigh permanent capital-loss scenarios",
        weight=1.2,
    ),
]


def parameter_count() -> int:
    return len(PARAMETERS)


def parameters_by_category() -> dict[ParamCategory, list[ParameterDef]]:
    out: dict[ParamCategory, list[ParameterDef]] = {}
    for p in PARAMETERS:
        out.setdefault(p.category, []).append(p)
    return out


def hard_gate_parameters() -> list[ParameterDef]:
    return [p for p in PARAMETERS if p.hard_gate]
