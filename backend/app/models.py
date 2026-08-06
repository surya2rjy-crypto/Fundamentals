"""Pydantic models for Q10 Multibagger Desk."""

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


class Conviction(str, Enum):
    FIVE = "5"
    FOUR_HALF = "4.5"
    FOUR = "4"
    WATCH = "watch"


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


class ParameterDef(BaseModel):
    id: str
    name: str
    category: ParamCategory
    description: str
    weight: float = 1.0
    hard_gate: bool = False


class ParameterScore(BaseModel):
    id: str
    name: str
    category: ParamCategory
    score: float = Field(..., ge=0, le=10)
    weight: float = 1.0
    note: str = ""
    hard_gate: bool = False
    gate_status: GateStatus = GateStatus.UNKNOWN


class CategoryScore(BaseModel):
    category: ParamCategory
    label: str
    score: float = Field(..., ge=0, le=10)
    max_score: float = 10
    parameter_count: int
    parameters: list[ParameterScore]


class OwnershipSnapshot(BaseModel):
    promoter_pct: Optional[float] = None
    fii_pct: Optional[float] = None
    dii_pct: Optional[float] = None
    promoter_change_qoq: Optional[float] = None
    fii_change_qoq: Optional[float] = None
    dii_change_qoq: Optional[float] = None
    promoter_pledge_pct: Optional[float] = None
    notes: str = ""


class ResultsSnapshot(BaseModel):
    quarter_label: str = "Q1 FY27"
    revenue_growth_yoy: Optional[float] = None
    ebitda_growth_yoy: Optional[float] = None
    pat_growth_yoy: Optional[float] = None
    ebitda_margin: Optional[float] = None
    order_book_comment: str = ""
    guidance_comment: str = ""
    results_grade: str = "Good"  # Excellent | Strong | Good


class LiveMetrics(BaseModel):
    price: Optional[float] = None
    market_cap_cr: Optional[float] = None
    pe: Optional[float] = None
    pb: Optional[float] = None
    roe: Optional[float] = None
    debt_to_equity: Optional[float] = None
    profit_margin: Optional[float] = None
    revenue_growth: Optional[float] = None
    earnings_growth: Optional[float] = None
    free_cashflow_cr: Optional[float] = None
    dividend_yield: Optional[float] = None
    week52_high: Optional[float] = None
    week52_low: Optional[float] = None
    beta: Optional[float] = None
    fetched: bool = False
    error: Optional[str] = None


class HardGateResult(BaseModel):
    id: str
    label: str
    status: GateStatus
    value: str
    requirement: str
    detail: str = ""


class StockProfile(BaseModel):
    symbol: str
    name: str
    nse_ticker: str
    sector: str
    theme: ThemeId
    conviction: Conviction
    stars: float = Field(..., ge=0, le=5)
    thesis: str
    macro_tailwind: str
    policy_drivers: list[str] = Field(default_factory=list)
    ownership: OwnershipSnapshot
    results: ResultsSnapshot
    management_quality: str
    con_call_outlook: str
    governance_note: str
    red_flags: list[str] = Field(default_factory=list)
    competitive_moat: str
    growth_runway_yrs: str = "2–5"
    why_multibagger: str
    risks: list[str] = Field(default_factory=list)
    in_top10: bool = False
    top10_rank: Optional[int] = None


class StressTestResult(BaseModel):
    symbol: str
    name: str
    theme: ThemeId
    stars: float
    conviction: Conviction
    overall_score: float = Field(..., ge=0, le=10)
    grade: str  # 10/10, 9/10, etc.
    gates_passed: int
    gates_total: int
    hard_gates: list[HardGateResult]
    categories: list[CategoryScore]
    parameter_count: int
    live: LiveMetrics
    thesis: str
    red_flags: list[str]
    multibagger_probability: str  # High | Medium-High | Medium | Speculative
    summary: str


class ThemeMeta(BaseModel):
    id: ThemeId
    title: str
    headline: str
    policy_backdrop: str
    positive_points: list[str]
    best_names: list[str]
    structural_drivers: list[str]


class WatchlistItem(BaseModel):
    rank: int
    symbol: str
    name: str
    sector: str
    theme: ThemeId
    stars: float
    results_grade: str
    promoter_pct: Optional[float]
    fii_pct: Optional[float]
    dii_change: Optional[float]
    overall_score: Optional[float] = None
    grade: Optional[str] = None
    multibagger_probability: Optional[str] = None


class DeskSummary(BaseModel):
    product: str
    tagline: str
    criteria: list[str]
    parameter_count: int
    watchlist_count: int
    theme_count: int
    highest_conviction: list[str]
    top10: list[str]
    disclaimer: str


class StressTestRequest(BaseModel):
    symbols: Optional[list[str]] = None
    min_score: float = Field(default=7.0, ge=0, le=10)
    require_hard_gates: bool = True
    refresh: bool = False
    theme: Optional[ThemeId] = None


class StressTestResponse(BaseModel):
    generated_at: str
    criteria_summary: list[str]
    parameter_count: int
    screened: int
    results: list[StressTestResult]
    disclaimer: str


class HealthResponse(BaseModel):
    status: str
    product: str
    universe_size: int
    parameter_count: int


class ErrorBody(BaseModel):
    detail: str
    extras: Optional[dict[str, Any]] = None
