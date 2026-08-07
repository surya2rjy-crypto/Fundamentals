"""Pydantic models for the Indian Stock Selection Framework."""

from __future__ import annotations

from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class StrategyType(str, Enum):
    BUY_HOLD = "buy_hold"
    MULTIBAGGER = "multibagger"
    SWING = "swing"


class StrategyMeta(BaseModel):
    id: StrategyType
    title: str
    horizon: str
    tagline: str
    objective: str
    key_filters: list[str]
    risk_note: str


class StockMetrics(BaseModel):
    symbol: str
    name: str
    sector: str
    exchange: str = "NSE"
    price: Optional[float] = None
    market_cap_cr: Optional[float] = None
    pe: Optional[float] = None
    pb: Optional[float] = None
    roe: Optional[float] = None
    roa: Optional[float] = None
    debt_to_equity: Optional[float] = None
    profit_margin: Optional[float] = None
    revenue_growth: Optional[float] = None
    earnings_growth: Optional[float] = None
    dividend_yield: Optional[float] = None
    beta: Optional[float] = None
    avg_volume: Optional[float] = None
    week52_high: Optional[float] = None
    week52_low: Optional[float] = None
    distance_from_high_pct: Optional[float] = None
    position_in_52w_range: Optional[float] = None
    free_cashflow_cr: Optional[float] = None
    research_sector_id: Optional[str] = None
    research_tier: Optional[int] = None


class ScoreBreakdown(BaseModel):
    total: float = Field(..., ge=0, le=100)
    quality: float = 0
    growth: float = 0
    valuation: float = 0
    balance_sheet: float = 0
    momentum: float = 0
    liquidity: float = 0
    # Institutional 100-pt components
    sector_outlook: float = 0
    government_support: float = 0
    revenue_growth_score: float = 0
    profit_growth_score: float = 0
    roe_roce_score: float = 0
    cash_flow_score: float = 0
    debt_score: float = 0
    management_score: float = 0
    technical_score: float = 0
    category_scores: dict[str, float] = Field(default_factory=dict)
    weights_used: dict[str, int] = Field(default_factory=dict)
    reasons: list[str] = Field(default_factory=list)
    flags: list[str] = Field(default_factory=list)


class ScreenedStock(BaseModel):
    rank: int
    metrics: StockMetrics
    score: ScoreBreakdown
    verdict: str
    fit: str
    interpretation: str = ""
    pipeline_stage: Optional[int] = None


class ScreenRequest(BaseModel):
    strategy: StrategyType
    limit: int = Field(default=25, ge=5, le=100)
    min_score: float = Field(default=55, ge=0, le=100)
    sectors: Optional[list[str]] = None
    research_sector_ids: Optional[list[str]] = None
    tier_max: Optional[int] = Field(default=None, ge=1, le=3)
    refresh: bool = False


class ScreenResponse(BaseModel):
    strategy: StrategyMeta
    generated_at: str
    universe_size: int
    screened: int
    results: list[ScreenedStock]
    methodology_summary: list[str]
    disclaimer: str


class PipelineStageResult(BaseModel):
    stage: int
    name: str
    from_count: str
    to_count: str
    focus: str
    candidate_count: int
    results: list[ScreenedStock]


class PipelineResponse(BaseModel):
    strategy: StrategyMeta
    generated_at: str
    universe_size: int
    stages: list[PipelineStageResult]
    high_conviction: list[ScreenedStock]
    disclaimer: str


class HealthResponse(BaseModel):
    status: str
    universe_size: int
    cache_entries: int
    app: str = "NiveshLens Institutional Framework"


class UniverseItem(BaseModel):
    symbol: str
    name: str
    sector: str


class ErrorBody(BaseModel):
    detail: str
    extras: Optional[dict[str, Any]] = None
