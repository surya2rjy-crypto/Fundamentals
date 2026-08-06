#!/usr/bin/env python3
"""CLI: run the live Q10 screen (output changes with filings/quotes)."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.models import ScreenRequest  # noqa: E402
from app.screener import run_screen  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Q10 live multibagger screen")
    parser.add_argument("--min-score", type=float, default=7.0)
    parser.add_argument("--limit", type=int, default=25)
    parser.add_argument("--min-promoter", type=float, default=55.0)
    parser.add_argument("--min-fii", type=float, default=5.0)
    parser.add_argument("--theme", type=str, default="")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--allow-failing-gates", action="store_true")
    parser.add_argument("--csv", type=str, default="")
    args = parser.parse_args()

    req = ScreenRequest(
        min_score=args.min_score,
        limit=args.limit,
        min_promoter=args.min_promoter,
        min_fii=args.min_fii,
        refresh=args.refresh,
        require_all_hard_gates=not args.allow_failing_gates,
        theme=args.theme or None,  # type: ignore[arg-type]
    )
    resp = run_screen(req)
    print(f"Fetched {resp.fetched}/{resp.universe_size} · passed gates {resp.passed_gates} · listed {len(resp.results)}")
    print(f"{'Rk':<3} {'Sym':<12} {'Score':>5} {'Gates':>7} {'Prom':>6} {'FII':>6} {'DIIΔ':>6} {'Rev%':>6} Name")
    print("-" * 90)
    for r in resp.results:
        s = r.stock
        print(
            f"{r.rank:<3} {r.symbol:<12} {r.overall_score:>5.1f} "
            f"{r.gates_passed}/{r.gates_total:<5} "
            f"{(s.promoter_pct or 0):>6.1f} {(s.fii_pct or 0):>6.1f} "
            f"{(s.dii_change_qoq or 0):>+6.1f} {(s.revenue_growth_yoy or 0):>6.1f} {r.name}"
        )

    if args.csv:
        path = Path(args.csv)
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(
                [
                    "rank",
                    "symbol",
                    "score",
                    "gates",
                    "promoter",
                    "fii",
                    "dii_chg",
                    "rev_yoy",
                    "pat_yoy",
                    "name",
                ]
            )
            for r in resp.results:
                s = r.stock
                w.writerow(
                    [
                        r.rank,
                        r.symbol,
                        r.overall_score,
                        f"{r.gates_passed}/{r.gates_total}",
                        s.promoter_pct,
                        s.fii_pct,
                        s.dii_change_qoq,
                        s.revenue_growth_yoy,
                        s.pat_growth_yoy,
                        r.name,
                    ]
                )
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
