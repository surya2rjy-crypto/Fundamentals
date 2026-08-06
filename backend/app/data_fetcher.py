"""Live market data enrichment via Yahoo Finance (NSE tickers)."""

from __future__ import annotations

import logging
import time
from typing import Optional

from .models import LiveMetrics
from .watchlist import STOCKS

logger = logging.getLogger(__name__)

_CACHE: dict[str, tuple[float, LiveMetrics]] = {}
_CACHE_TTL_SEC = 60 * 30  # 30 minutes


def _to_cr(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value) / 1e7
    except (TypeError, ValueError):
        return None


def _pct(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value) * 100 if abs(float(value)) <= 1.5 else float(value)
    except (TypeError, ValueError):
        return None


def fetch_live(symbol: str, nse_ticker: str, *, refresh: bool = False) -> LiveMetrics:
    now = time.time()
    if not refresh and symbol in _CACHE:
        ts, metrics = _CACHE[symbol]
        if now - ts < _CACHE_TTL_SEC:
            return metrics

    try:
        import yfinance as yf

        t = yf.Ticker(nse_ticker)
        info = t.info or {}
        price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")
        metrics = LiveMetrics(
            price=float(price) if price is not None else None,
            market_cap_cr=_to_cr(info.get("marketCap")),
            pe=float(info["trailingPE"]) if info.get("trailingPE") is not None else None,
            pb=float(info["priceToBook"]) if info.get("priceToBook") is not None else None,
            roe=_pct(info.get("returnOnEquity")),
            debt_to_equity=(
                float(info["debtToEquity"]) / 100.0
                if info.get("debtToEquity") is not None
                else None
            ),
            profit_margin=_pct(info.get("profitMargins")),
            revenue_growth=_pct(info.get("revenueGrowth")),
            earnings_growth=_pct(info.get("earningsGrowth")),
            free_cashflow_cr=_to_cr(info.get("freeCashflow")),
            dividend_yield=_pct(info.get("dividendYield")),
            week52_high=float(info["fiftyTwoWeekHigh"]) if info.get("fiftyTwoWeekHigh") else None,
            week52_low=float(info["fiftyTwoWeekLow"]) if info.get("fiftyTwoWeekLow") else None,
            beta=float(info["beta"]) if info.get("beta") is not None else None,
            fetched=True,
        )
        _CACHE[symbol] = (now, metrics)
        return metrics
    except Exception as exc:  # noqa: BLE001
        logger.warning("Live fetch failed for %s: %s", symbol, exc)
        metrics = LiveMetrics(fetched=False, error=str(exc))
        _CACHE[symbol] = (now, metrics)
        return metrics


def prefetch_all(*, refresh: bool = False) -> dict[str, LiveMetrics]:
    out: dict[str, LiveMetrics] = {}
    for stock in STOCKS:
        out[stock.symbol] = fetch_live(stock.symbol, stock.nse_ticker, refresh=refresh)
    return out


def cache_size() -> int:
    return len(_CACHE)
