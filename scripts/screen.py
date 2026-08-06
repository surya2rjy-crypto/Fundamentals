#!/usr/bin/env python3
"""CLI: run Q10 stress-test and print / optionally export CSV."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.data_fetcher import fetch_live  # noqa: E402
from app.stress_test import stress_test_stock  # noqa: E402
from app.watchlist import STOCKS, get_stock, top10_symbols  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Q10 Multibagger Desk CLI")
    parser.add_argument("--top10", action="store_true", help="Only Top 10 watchlist")
    parser.add_argument("--min-score", type=float, default=0.0)
    parser.add_argument("--csv", type=str, default="", help="Write CSV path")
    parser.add_argument("--refresh", action="store_true", help="Refresh live quotes")
    args = parser.parse_args()

    symbols = top10_symbols() if args.top10 else [s.symbol for s in STOCKS]
    rows = []
    for sym in symbols:
        stock = get_stock(sym)
        if not stock:
            continue
        live = fetch_live(stock.symbol, stock.nse_ticker, refresh=args.refresh)
        result = stress_test_stock(stock, live)
        if result.overall_score < args.min_score:
            continue
        rows.append((stock, result, live))

    rows.sort(key=lambda x: (-x[1].overall_score, -x[0].stars))

    print(f"{'Sym':<12} {'Score':>5} {'Grade':>5} {'Gates':>7} {'Prob':<12} Name")
    print("-" * 72)
    for stock, result, _live in rows:
        print(
            f"{stock.symbol:<12} {result.overall_score:>5.1f} {result.grade:>5} "
            f"{result.gates_passed}/{result.gates_total:<5} {result.multibagger_probability:<12} {stock.name}"
        )

    if args.csv:
        path = Path(args.csv)
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(
                [
                    "symbol",
                    "name",
                    "score",
                    "grade",
                    "gates",
                    "multibagger_probability",
                    "promoter_pct",
                    "fii_pct",
                    "stars",
                ]
            )
            for stock, result, _live in rows:
                writer.writerow(
                    [
                        stock.symbol,
                        stock.name,
                        result.overall_score,
                        result.grade,
                        f"{result.gates_passed}/{result.gates_total}",
                        result.multibagger_probability,
                        stock.ownership.promoter_pct,
                        stock.ownership.fii_pct,
                        stock.stars,
                    ]
                )
        print(f"\nWrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
