"""Pydantic models for the Indian fundamentals screener."""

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
    roe: Optional[float] = None  # as %
    roa: Optional[float] = None  # as %
    debt_to_equity: Optional[float] = None
    profit_margin: Optional[float] = None  # as %
    revenue_growth: Optional[float] = None  # as %
    earnings_growth: Optional[float] = None  # as %
    dividend_yield: Optional[float] = None  # as %
    beta: Optional[float] = None
    avg_volume: Optional[float] = None
    week52_high: Optional[float] = None
    week52_low: Optional[float] = None
    distance_from_high_pct: Optional[float] = None
    position_in_52w_range: Optional[float] = None  # 0-100
    free_cashflow_cr: Optional[float] = None


class ScoreBreakdown(BaseModel):
    total: float = Field(..., ge=0, le=100)
    quality: float = 0
    growth: float = 0
    valuation: float = 0
    balance_sheet: float = 0
    momentum: float = 0
    liquidity: float = 0
    reasons: list[str] = Field(default_factory=list)
    flags: list[str] = Field(default_factory=list)


class ScreenedStock(BaseModel):
    rank: int
    metrics: StockMetrics
    score: ScoreBreakdown
    verdict: str
    fit: str


class ScreenRequest(BaseModel):
    strategy: StrategyType
    limit: int = Field(default=25, ge=5, le=100)
    min_score: float = Field(default=55, ge=0, le=100)
    sectors: Optional[list[str]] = None
    refresh: bool = False


class ScreenResponse(BaseModel):
    strategy: StrategyMeta
    generated_at: str
    universe_size: int
    screened: int
    results: list[ScreenedStock]
    methodology_summary: list[str]
    disclaimer: str


class HealthResponse(BaseModel):
    status: str
    universe_size: int
    cache_entries: int


class UniverseItem(BaseModel):
    symbol: str
    name: str
    sector: str


class ErrorBody(BaseModel):
    detail: str
    extras: Optional[dict[str, Any]] = None
