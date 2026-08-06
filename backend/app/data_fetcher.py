"""Combine Yahoo Finance quotes with Screener.in ownership/results."""

from __future__ import annotations

import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Optional

import yfinance as yf

from .models import LiveStock, ThemeId
from .screener_in import cache_size as screener_cache_size
from .screener_in import clear_cache as clear_screener_cache
from .screener_in import fetch_screener_fundamentals
from .universe import UNIVERSE, get_meta

logger = logging.getLogger(__name__)

_YF_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}
_LOCK = threading.Lock()
_YF_TTL = 60 * 45


def _safe_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != number:
        return None
    return number


def _pct_ratio(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    return round(value * 100 if abs(value) <= 1.5 else value, 2)


def fetch_yahoo(symbol: str, *, force: bool = False) -> dict[str, Any]:
    now = time.time()
    with _LOCK:
        cached = _YF_CACHE.get(symbol)
        if cached and not force and now - cached[0] < _YF_TTL:
            return cached[1]

    out: dict[str, Any] = {"ok": False}
    try:
        info = yf.Ticker(f"{symbol}.NS").info or {}
        raw_de = _safe_float(info.get("debtToEquity"))
        out = {
            "ok": True,
            "price": _safe_float(info.get("currentPrice") or info.get("regularMarketPrice")),
            "market_cap_cr": (
                round(mc / 1e7, 2) if (mc := _safe_float(info.get("marketCap"))) else None
            ),
            "pe": _safe_float(info.get("trailingPE")),
            "pb": _safe_float(info.get("priceToBook")),
            "roe": _pct_ratio(_safe_float(info.get("returnOnEquity"))),
            "debt_to_equity": round(raw_de / 100, 3) if raw_de is not None else None,
            "profit_margin": _pct_ratio(_safe_float(info.get("profitMargins"))),
            "free_cashflow_cr": (
                round(fcf / 1e7, 2) if (fcf := _safe_float(info.get("freeCashflow"))) else None
            ),
            "yahoo_rev_growth": _pct_ratio(_safe_float(info.get("revenueGrowth"))),
            "yahoo_earn_growth": _pct_ratio(_safe_float(info.get("earningsGrowth"))),
            "insider_pct": _pct_ratio(_safe_float(info.get("heldPercentInsiders"))),
            "institution_pct": _pct_ratio(_safe_float(info.get("heldPercentInstitutions"))),
            "name": info.get("longName") or info.get("shortName"),
        }
    except Exception as exc:  # noqa: BLE001
        out = {"ok": False, "error": str(exc)}

    with _LOCK:
        _YF_CACHE[symbol] = (now, out)
    return out


def build_live_stock(meta: dict[str, str], *, force: bool = False) -> LiveStock:
    symbol = meta["symbol"]
    notes: list[str] = []
    yf_data = fetch_yahoo(symbol, force=force)
    sc = fetch_screener_fundamentals(symbol, force=force)

    name = sc.get("name") or yf_data.get("name") or meta["name"]
    theme = ThemeId(meta["theme"])

    rev = sc.get("revenue_growth_yoy")
    if rev is None and yf_data.get("yahoo_rev_growth") is not None:
        rev = yf_data["yahoo_rev_growth"]
        notes.append("Revenue growth fallback: Yahoo")

    pat = sc.get("pat_growth_yoy")
    if pat is None and yf_data.get("yahoo_earn_growth") is not None:
        pat = yf_data["yahoo_earn_growth"]
        notes.append("PAT growth fallback: Yahoo")

    promoter = sc.get("promoter_pct")
    if promoter is None and yf_data.get("insider_pct") is not None:
        promoter = yf_data["insider_pct"]
        notes.append("Promoter approx from Yahoo insiders%")

    fii = sc.get("fii_pct")
    dii = sc.get("dii_pct")
    if fii is None and dii is None and yf_data.get("institution_pct") is not None:
        notes.append("FII/DII split unavailable — institutional% only from Yahoo")

    roe = sc.get("roe_screener") or yf_data.get("roe")

    data_ok = bool(sc.get("ok") or yf_data.get("ok"))
    if not sc.get("ok"):
        notes.append(f"Screener.in incomplete: {sc.get('error')}")

    return LiveStock(
        symbol=symbol,
        name=str(name),
        sector=meta["sector"],
        theme=theme,
        price=yf_data.get("price"),
        market_cap_cr=yf_data.get("market_cap_cr"),
        pe=yf_data.get("pe"),
        pb=yf_data.get("pb"),
        roe=roe,
        debt_to_equity=yf_data.get("debt_to_equity"),
        profit_margin=yf_data.get("profit_margin"),
        free_cashflow_cr=yf_data.get("free_cashflow_cr"),
        revenue_growth_yoy=rev,
        ebitda_growth_yoy=sc.get("ebitda_growth_yoy"),
        pat_growth_yoy=pat,
        ebitda_margin=sc.get("ebitda_margin"),
        results_grade=sc.get("results_grade") or "Unknown",
        latest_quarter=sc.get("latest_quarter"),
        promoter_pct=promoter,
        fii_pct=fii,
        dii_pct=dii,
        promoter_change_qoq=sc.get("promoter_change_qoq"),
        fii_change_qoq=sc.get("fii_change_qoq"),
        dii_change_qoq=sc.get("dii_change_qoq"),
        shareholding_as_of=sc.get("as_of"),
        insider_pct_yahoo=yf_data.get("insider_pct"),
        institution_pct_yahoo=yf_data.get("institution_pct"),
        data_ok=data_ok,
        data_notes=notes,
    )


def fetch_universe(
    *,
    force: bool = False,
    symbols: list[str] | None = None,
    max_workers: int = 6,
) -> list[LiveStock]:
    metas = UNIVERSE
    if symbols:
        wanted = {s.upper() for s in symbols}
        metas = [m for m in metas if m["symbol"] in wanted]

    results: list[LiveStock] = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {pool.submit(build_live_stock, meta, force=force): meta for meta in metas}
        for fut in as_completed(futures):
            meta = futures[fut]
            try:
                results.append(fut.result())
            except Exception as exc:  # noqa: BLE001
                logger.warning("Failed %s: %s", meta["symbol"], exc)
    results.sort(key=lambda s: s.symbol)
    return results


def fetch_one(symbol: str, *, force: bool = False) -> LiveStock | None:
    meta = get_meta(symbol)
    if not meta:
        # allow ad-hoc symbol not in universe
        meta = {
            "symbol": symbol.upper(),
            "name": symbol.upper(),
            "sector": "Unknown",
            "theme": ThemeId.EXPORT_MFG.value,
        }
    return build_live_stock(meta, force=force)


def cache_size() -> int:
    with _LOCK:
        return len(_YF_CACHE) + screener_cache_size()


def clear_cache() -> None:
    with _LOCK:
        _YF_CACHE.clear()
    clear_screener_cache()
