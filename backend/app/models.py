"""Models for the live Q10 multibagger screener."""

from __future__ import annotations

from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class ThemeId(str, Enum):
    DEFENCE = "defence"
    POWER = "power"
    EMS = "ems"
    SPECIALTY_CHEM = "specialty_chem"
    DIGITAL_GOV = "digital_gov"
    EXPORT_MFG = "export_mfg"
    AUTO_ANCILLARY = "auto_ancillary"


class GateStatus(str, Enum):
    PASS = "pass"
    SOFT_PASS = "soft_pass"
    FAIL = "fail"
    UNKNOWN = "unknown"


class ParamCategory(str, Enum):
    RESULTS = "results"
    OWNERSHIP = "ownership"
    MACRO = "macro"
    MANAGEMENT = "management"
    GOVERNANCE = "governance"
    BALANCE_SHEET = "balance_sheet"
    QUALITY = "quality"
    GROWTH_RUNWAY = "growth_runway"
    VALUATION = "valuation"
    MOAT = "moat"
    MULTIBAGGER = "multibagger"


class LiveStock(BaseModel):
    symbol: str
    name: str
    sector: str
    theme: ThemeId
    price: Optional[float] = None
    market_cap_cr: Optional[float] = None
    pe: Optional[float] = None
    pb: Optional[float] = None
    roe: Optional[float] = None
    debt_to_equity: Optional[float] = None
    profit_margin: Optional[float] = None
    free_cashflow_cr: Optional[float] = None
    revenue_growth_yoy: Optional[float] = None
    ebitda_growth_yoy: Optional[float] = None
    pat_growth_yoy: Optional[float] = None
    ebitda_margin: Optional[float] = None
    results_grade: str = "Unknown"
    latest_quarter: Optional[str] = None
    promoter_pct: Optional[float] = None
    fii_pct: Optional[float] = None
    dii_pct: Optional[float] = None
    promoter_change_qoq: Optional[float] = None
    fii_change_qoq: Optional[float] = None
    dii_change_qoq: Optional[float] = None
    shareholding_as_of: Optional[str] = None
    insider_pct_yahoo: Optional[float] = None
    institution_pct_yahoo: Optional[float] = None
    data_ok: bool = False
    data_notes: list[str] = Field(default_factory=list)


class HardGateResult(BaseModel):
    id: str
    label: str
    status: GateStatus
    value: str
    requirement: str
    detail: str = ""
    live: bool = True


class CategoryScore(BaseModel):
    category: ParamCategory
    label: str
    score: float
    detail: str = ""


class ScreenedStock(BaseModel):
    rank: int
    symbol: str
    name: str
    sector: str
    theme: ThemeId
    overall_score: float
    grade: str
    gates_passed: int
    gates_total: int
    hard_gates: list[HardGateResult]
    categories: list[CategoryScore]
    stock: LiveStock
    multibagger_probability: str
    why: str
    fails: list[str] = Field(default_factory=list)


class CriterionId(str, Enum):
    RESULTS = "results"
    FII_DII = "fii_dii"
    PROMOTER = "promoter"
    MACRO_POLICY = "macro_policy"
    CON_CALL = "con_call"
    GOVERNANCE = "governance"
    RUNWAY = "runway"


class CriterionDef(BaseModel):
    id: CriterionId
    title: str
    short_title: str
    description: str
    gate_ids: list[str]
    require_all_gates: bool = True
    sort_hint: str = ""


class ScreenRequest(BaseModel):
    min_score: float = Field(default=7.0, ge=0, le=10)
    limit: int = Field(default=25, ge=5, le=100)
    theme: Optional[ThemeId] = None
    require_all_hard_gates: bool = True
    allow_soft_pass: bool = True
    min_promoter: float = Field(default=55.0, ge=0, le=100)
    min_fii: float = Field(default=5.0, ge=0, le=100)
    min_dii: float = Field(default=5.0, ge=0, le=100)
    refresh: bool = False
    policy_themes_only: bool = True


class ScreenResponse(BaseModel):
    generated_at: str
    universe_size: int
    fetched: int
    screened: int
    passed_gates: int
    criteria: list[str]
    results: list[ScreenedStock]
    disclaimer: str
    data_as_of_note: str
    mode: str = "combination"
    active_criterion: Optional[CriterionId] = None
    active_criterion_title: Optional[str] = None


class CriterionListBundle(BaseModel):
    """All individual lists + the full combination in one response."""

    generated_at: str
    universe_size: int
    fetched: int
    disclaimer: str
    data_as_of_note: str
    individual: dict[str, ScreenResponse]
    combination: ScreenResponse
    criterion_catalog: list[CriterionDef]



class ThemeMeta(BaseModel):
    id: ThemeId
    title: str
    headline: str
    policy_backdrop: str
    structural_drivers: list[str]


class DeskSummary(BaseModel):
    product: str
    tagline: str
    criteria: list[str]
    parameter_count: int
    universe_size: int
    theme_count: int
    mode: str
    disclaimer: str


class HealthResponse(BaseModel):
    status: str
    product: str
    universe_size: int
    cache_entries: int


class ParameterDef(BaseModel):
    id: str
    name: str
    category: ParamCategory
    description: str
    weight: float = 1.0
    hard_gate: bool = False


class ErrorBody(BaseModel):
    detail: str
    extras: Optional[dict[str, Any]] = None
