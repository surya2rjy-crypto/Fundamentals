"""Fetch live shareholding + quarterly results from Screener.in.

Data is scraped from public HTML pages and cached. Numbers can lag
exchange filings — always verify before acting.
"""

from __future__ import annotations

import logging
import re
import threading
import time
from typing import Any, Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}
_LOCK = threading.Lock()
_TTL = 60 * 60 * 6  # 6 hours — shareholding is quarterly
_SESSION = requests.Session()
_SESSION.headers.update(
    {
        "User-Agent": (
            "Mozilla/5.0 (compatible; Q10Desk/1.0; +https://localhost; research)"
        ),
        "Accept-Language": "en-IN,en;q=0.9",
    }
)


def _pct(text: str) -> Optional[float]:
    text = text.strip().replace(",", "").replace("%", "")
    if not text or text in {"-", "—"}:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _num(text: str) -> Optional[float]:
    text = text.strip().replace(",", "")
    if not text or text in {"-", "—"}:
        return None
    # handle 1,25,713 style already comma-stripped; also crore values
    try:
        return float(text)
    except ValueError:
        return None


def _parse_shareholding_table(table) -> dict[str, Any]:
    rows = table.find_all("tr")
    if len(rows) < 2:
        return {}
    headers = [c.get_text(strip=True) for c in rows[0].find_all(["th", "td"])]
    # first cell is label column
    periods = headers[1:]
    data: dict[str, list[Optional[float]]] = {}
    for row in rows[1:]:
        cells = [c.get_text(strip=True) for c in row.find_all(["th", "td"])]
        if not cells:
            continue
        label = re.sub(r"\+$", "", cells[0]).strip().lower()
        vals = [_pct(c) if "%" in c or label != "no. of shareholders" else _num(c) for c in cells[1:]]
        # screener puts % in cell text for holdings
        if label in {"promoters", "fiis", "diis", "public"}:
            vals = [_pct(c) for c in cells[1:]]
            data[label] = vals
    if not periods or not data:
        return {}

    def last(series: list[Optional[float]]) -> Optional[float]:
        for v in reversed(series):
            if v is not None:
                return v
        return None

    def prev(series: list[Optional[float]]) -> Optional[float]:
        seen = False
        for v in reversed(series):
            if v is None:
                continue
            if not seen:
                seen = True
                continue
            return v
        return None

    out: dict[str, Any] = {"periods": periods, "as_of": periods[-1] if periods else None}
    for key, alias in (("promoters", "promoter_pct"), ("fiis", "fii_pct"), ("diis", "dii_pct")):
        series = data.get(key, [])
        cur = last(series)
        prv = prev(series)
        out[alias] = cur
        out[alias.replace("_pct", "_change_qoq")] = (
            round(cur - prv, 2) if cur is not None and prv is not None else None
        )
    return out


def _parse_quarters_table(table) -> dict[str, Any]:
    rows = table.find_all("tr")
    if len(rows) < 2:
        return {}
    headers = [c.get_text(strip=True) for c in rows[0].find_all(["th", "td"])]
    periods = headers[1:]
    series: dict[str, list[Optional[float]]] = {}
    for row in rows[1:]:
        cells = [c.get_text(strip=True) for c in row.find_all(["th", "td"])]
        if not cells:
            continue
        label = re.sub(r"\+$", "", cells[0]).strip().lower()
        vals = []
        for c in cells[1:]:
            if "%" in c:
                vals.append(_pct(c))
            else:
                vals.append(_num(c))
        series[label] = vals

    def value_at(label: str, idx: int) -> Optional[float]:
        vals = series.get(label) or series.get(label.replace(" ", ""))
        # fuzzy
        for k, v in series.items():
            if label in k:
                if 0 <= idx < len(v):
                    return v[idx]
        return None

    def find_label(*candidates: str) -> Optional[str]:
        for c in candidates:
            for k in series:
                if c == k or c in k:
                    return k
        return None

    sales_key = find_label("sales", "revenue")
    op_key = find_label("operating profit")
    opm_key = find_label("opm")
    pat_key = find_label("net profit", "profit for the period", "pat")
    # Screener often uses "Net Profit"
    if pat_key is None:
        for k in series:
            if "net profit" in k:
                pat_key = k
                break

    n = len(periods)
    if n < 5:
        return {"periods": periods}

    # latest quarter vs same quarter last year (idx -4)
    latest = n - 1
    yoy = latest - 4

    def yoy_growth(key: Optional[str]) -> Optional[float]:
        if not key:
            return None
        vals = series[key]
        if latest >= len(vals) or yoy < 0 or yoy >= len(vals):
            return None
        a, b = vals[latest], vals[yoy]
        if a is None or b is None or b == 0:
            return None
        return round(((a - b) / abs(b)) * 100, 2)

    sales_yoy = yoy_growth(sales_key)
    pat_yoy = yoy_growth(pat_key)
    ebitda_yoy = yoy_growth(op_key)
    opm = None
    if opm_key and latest < len(series[opm_key]):
        opm = series[opm_key][latest]

    grade = "Watch"
    strengths = 0
    for g in (sales_yoy, ebitda_yoy, pat_yoy):
        if g is not None and g >= 25:
            strengths += 2
        elif g is not None and g >= 15:
            strengths += 1
        elif g is not None and g >= 8:
            strengths += 0.5
    if strengths >= 4:
        grade = "Excellent"
    elif strengths >= 2.5:
        grade = "Strong"
    elif strengths >= 1:
        grade = "Good"

    return {
        "periods": periods,
        "latest_quarter": periods[latest] if periods else None,
        "revenue_growth_yoy": sales_yoy,
        "ebitda_growth_yoy": ebitda_yoy,
        "pat_growth_yoy": pat_yoy,
        "ebitda_margin": opm,
        "results_grade": grade,
    }


def fetch_screener_fundamentals(symbol: str, *, force: bool = False) -> dict[str, Any]:
    """Return shareholding + quarterly growth for an NSE symbol."""
    symbol = symbol.upper()
    now = time.time()
    with _LOCK:
        cached = _CACHE.get(symbol)
        if cached and not force and now - cached[0] < _TTL:
            return cached[1]

    result: dict[str, Any] = {
        "symbol": symbol,
        "source": "screener.in",
        "ok": False,
        "error": None,
    }
    urls = [
        f"https://www.screener.in/company/{symbol}/consolidated/",
        f"https://www.screener.in/company/{symbol}/",
    ]
    html = None
    last_err = None
    for url in urls:
        try:
            resp = _SESSION.get(url, timeout=25)
            if resp.status_code == 200 and "Page Not Found" not in resp.text and "shareholding" in resp.text.lower():
                html = resp.text
                result["url"] = url
                break
            last_err = f"HTTP {resp.status_code}"
        except requests.RequestException as exc:
            last_err = str(exc)
            time.sleep(0.2)

    if not html:
        result["error"] = last_err or "not found"
        with _LOCK:
            _CACHE[symbol] = (now, result)
        return result

    try:
        soup = BeautifulSoup(html, "lxml")
        name_el = soup.select_one("h1")
        if name_el:
            result["name"] = name_el.get_text(strip=True)

        share_sec = soup.select_one("#shareholding")
        if share_sec:
            tables = share_sec.find_all("table")
            # quarterly table is usually first
            if tables:
                result.update(_parse_shareholding_table(tables[0]))

        quarters = soup.select_one("#quarters")
        if quarters:
            qtable = quarters.find("table")
            if qtable:
                result.update(_parse_quarters_table(qtable))

        # ratios shortcuts if present
        for li in soup.select("#top-ratios li, li.flex"):
            text = li.get_text(" ", strip=True)
            if "ROE" in text.upper():
                m = re.search(r"([\d.]+)\s*%", text)
                if m:
                    result["roe_screener"] = float(m.group(1))

        result["ok"] = bool(
            result.get("promoter_pct") is not None
            or result.get("revenue_growth_yoy") is not None
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("Parse failed for %s", symbol)
        result["error"] = f"parse: {exc}"

    with _LOCK:
        _CACHE[symbol] = (now, result)
    return result


def cache_size() -> int:
    with _LOCK:
        return len(_CACHE)


def clear_cache() -> None:
    with _LOCK:
        _CACHE.clear()
