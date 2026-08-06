"""Fetch and normalise NSE fundamentals via yfinance."""

from __future__ import annotations

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Optional

import yfinance as yf

from .models import StockMetrics
from .universe import NSE_UNIVERSE

logger = logging.getLogger(__name__)

# Simple in-process TTL cache to avoid hammering Yahoo during a session.
_CACHE: dict[str, tuple[float, StockMetrics]] = {}
_CACHE_LOCK = threading.Lock()
_CACHE_TTL_SECONDS = 60 * 45  # 45 minutes


def cache_size() -> int:
    with _CACHE_LOCK:
        return len(_CACHE)


def clear_cache() -> None:
    with _CACHE_LOCK:
        _CACHE.clear()


def _safe_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != number:  # NaN
        return None
    return number


def _pct(value: Optional[float], already_ratio: bool = True) -> Optional[float]:
    if value is None:
        return None
    return round(value * 100 if already_ratio else value, 2)


def _market_cap_cr(market_cap: Optional[float]) -> Optional[float]:
    if market_cap is None:
        return None
    return round(market_cap / 1e7, 2)  # INR crores


def _free_cashflow_cr(fcf: Optional[float]) -> Optional[float]:
    if fcf is None:
        return None
    return round(fcf / 1e7, 2)


def build_metrics(meta: dict[str, str], info: dict[str, Any]) -> StockMetrics:
    price = _safe_float(info.get("currentPrice") or info.get("regularMarketPrice"))
    high = _safe_float(info.get("fiftyTwoWeekHigh"))
    low = _safe_float(info.get("fiftyTwoWeekLow"))

    distance_from_high = None
    range_pos = None
    if price is not None and high is not None and high > 0:
        distance_from_high = round(((high - price) / high) * 100, 2)
    if price is not None and high is not None and low is not None and high > low:
        range_pos = round(((price - low) / (high - low)) * 100, 2)

    # Yahoo reports debtToEquity as percent-like (e.g. 36.6 = 0.366x)
    raw_de = _safe_float(info.get("debtToEquity"))
    debt_to_equity = round(raw_de / 100, 3) if raw_de is not None else None

    name = (
        info.get("longName")
        or info.get("shortName")
        or meta["name"]
    )

    return StockMetrics(
        symbol=meta["symbol"],
        name=str(name),
        sector=meta.get("sector") or str(info.get("sector") or "Unknown"),
        price=price,
        market_cap_cr=_market_cap_cr(_safe_float(info.get("marketCap"))),
        pe=_safe_float(info.get("trailingPE")),
        pb=_safe_float(info.get("priceToBook")),
        roe=_pct(_safe_float(info.get("returnOnEquity"))),
        roa=_pct(_safe_float(info.get("returnOnAssets"))),
        debt_to_equity=debt_to_equity,
        profit_margin=_pct(_safe_float(info.get("profitMargins"))),
        revenue_growth=_pct(_safe_float(info.get("revenueGrowth"))),
        earnings_growth=_pct(_safe_float(info.get("earningsGrowth"))),
        dividend_yield=_safe_float(info.get("dividendYield")),
        beta=_safe_float(info.get("beta")),
        avg_volume=_safe_float(info.get("averageVolume") or info.get("averageVolume10days")),
        week52_high=high,
        week52_low=low,
        distance_from_high_pct=distance_from_high,
        position_in_52w_range=range_pos,
        free_cashflow_cr=_free_cashflow_cr(_safe_float(info.get("freeCashflow"))),
    )


def fetch_one(meta: dict[str, str], *, force: bool = False) -> Optional[StockMetrics]:
    symbol = meta["symbol"]
    now = time.time()

    with _CACHE_LOCK:
        cached = _CACHE.get(symbol)
        if cached and not force and now - cached[0] < _CACHE_TTL_SECONDS:
            return cached[1]

    ticker = f"{symbol}.NS"
    try:
        info = yf.Ticker(ticker).info or {}
        if not info or (info.get("trailingPE") is None and info.get("currentPrice") is None and info.get("regularMarketPrice") is None):
            logger.warning("Sparse quote for %s", ticker)
        metrics = build_metrics(meta, info)
    except Exception as exc:  # noqa: BLE001 - network/parser noise from yfinance
        logger.exception("Failed fetching %s: %s", ticker, exc)
        return None

    with _CACHE_LOCK:
        _CACHE[symbol] = (now, metrics)
    return metrics


def fetch_universe(
    *,
    force: bool = False,
    symbols: Optional[list[str]] = None,
) -> list[StockMetrics]:
    selected = NSE_UNIVERSE
    if symbols:
        wanted = {s.upper() for s in symbols}
        selected = [m for m in NSE_UNIVERSE if m["symbol"] in wanted]

    results: list[StockMetrics] = []
    workers = 8
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(fetch_one, meta, force=force): meta["symbol"]
            for meta in selected
        }
        for future in as_completed(futures):
            symbol = futures[future]
            try:
                metrics = future.result()
            except Exception as exc:  # noqa: BLE001
                logger.exception("Universe worker failed for %s: %s", symbol, exc)
                continue
            if metrics is not None:
                results.append(metrics)
    # Stable order matching curated universe
    order = {item["symbol"]: idx for idx, item in enumerate(NSE_UNIVERSE)}
    results.sort(key=lambda m: order.get(m.symbol, 10_000))
    return results


def _is_fresh(symbol: str) -> bool:
    with _CACHE_LOCK:
        cached = _CACHE.get(symbol)
        if not cached:
            return False
        return time.time() - cached[0] < _CACHE_TTL_SECONDS


def warm_cache_if_empty() -> None:
    if cache_size() == 0:
        fetch_universe(force=False)
