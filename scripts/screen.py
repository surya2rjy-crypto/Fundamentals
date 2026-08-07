#!/usr/bin/env python3
"""CLI: individual criterion lists and/or full combination screen."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.models import CriterionId, ScreenRequest  # noqa: E402
from app.screener import (  # noqa: E402
    run_all_lists,
    run_individual_criterion,
    run_screen,
)


def _print_table(title: str, results) -> None:
    print(f"\n=== {title} ({len(results)}) ===")
    print(f"{'Rk':<3} {'Sym':<12} {'Score':>5} {'Gates':>7} {'Prom':>6} {'FII':>6} {'DII':>6} {'Rev%':>6} Name")
    print("-" * 95)
    for r in results:
        s = r.stock
        print(
            f"{r.rank:<3} {r.symbol:<12} {r.overall_score:>5.1f} "
            f"{r.gates_passed}/{r.gates_total:<5} "
            f"{(s.promoter_pct or 0):>6.1f} {(s.fii_pct or 0):>6.1f} "
            f"{(s.dii_pct or 0):>6.1f} {(s.revenue_growth_yoy or 0):>6.1f} {r.name}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Q10 screener — individual lists and/or combination"
    )
    parser.add_argument("--min-score", type=float, default=7.0)
    parser.add_argument("--limit", type=int, default=25)
    parser.add_argument("--min-promoter", type=float, default=55.0)
    parser.add_argument("--min-fii", type=float, default=5.0)
    parser.add_argument("--min-dii", type=float, default=5.0)
    parser.add_argument("--theme", type=str, default="")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--allow-failing-gates", action="store_true")
    parser.add_argument(
        "--lists",
        action="store_true",
        help="Print every individual criterion list + combination",
    )
    parser.add_argument(
        "--criterion",
        type=str,
        default="",
        help="Single criterion id: results|fii_dii|promoter|macro_policy|con_call|governance|runway",
    )
    parser.add_argument("--csv", type=str, default="")
    args = parser.parse_args()

    req = ScreenRequest(
        min_score=args.min_score if not args.lists else 0.0,
        limit=args.limit,
        min_promoter=args.min_promoter,
        min_fii=args.min_fii,
        min_dii=args.min_dii,
        refresh=args.refresh,
        require_all_hard_gates=not args.allow_failing_gates,
        theme=args.theme or None,  # type: ignore[arg-type]
    )

    export_rows = []

    if args.lists:
        bundle = run_all_lists(req)
        print(
            f"Fetched {bundle.fetched}/{bundle.universe_size} · "
            f"individual lists + combination"
        )
        for cdef in bundle.criterion_catalog:
            resp = bundle.individual[cdef.id.value]
            _print_table(cdef.title, resp.results)
            for r in resp.results:
                export_rows.append(
                    {
                        "list": cdef.id.value,
                        "rank": r.rank,
                        "symbol": r.symbol,
                        "score": r.overall_score,
                        "name": r.name,
                    }
                )
        combo = bundle.combination
        # apply combination min-score filter for display if user asked
        combo_results = [r for r in combo.results if r.overall_score >= args.min_score][
            : args.limit
        ]
        for i, r in enumerate(combo_results, start=1):
            r.rank = i
        _print_table("COMBINATION (all criteria)", combo_results)
        for r in combo_results:
            export_rows.append(
                {
                    "list": "combination",
                    "rank": r.rank,
                    "symbol": r.symbol,
                    "score": r.overall_score,
                    "name": r.name,
                }
            )
    elif args.criterion:
        try:
            cid = CriterionId(args.criterion)
        except ValueError:
            print(
                f"Unknown criterion '{args.criterion}'. "
                "Use: results, fii_dii, promoter, macro_policy, con_call, governance, runway",
                file=sys.stderr,
            )
            return 2
        req.min_score = 0.0
        resp = run_individual_criterion(cid, req)
        print(
            f"Fetched {resp.fetched}/{resp.universe_size} · "
            f"passed {resp.passed_gates} · listed {len(resp.results)}"
        )
        _print_table(resp.active_criterion_title or args.criterion, resp.results)
        for r in resp.results:
            export_rows.append(
                {
                    "list": args.criterion,
                    "rank": r.rank,
                    "symbol": r.symbol,
                    "score": r.overall_score,
                    "name": r.name,
                }
            )
    else:
        resp = run_screen(req)
        print(
            f"Fetched {resp.fetched}/{resp.universe_size} · "
            f"passed gates {resp.passed_gates} · listed {len(resp.results)}"
        )
        _print_table("COMBINATION", resp.results)
        for r in resp.results:
            s = r.stock
            export_rows.append(
                {
                    "list": "combination",
                    "rank": r.rank,
                    "symbol": r.symbol,
                    "score": r.overall_score,
                    "gates": f"{r.gates_passed}/{r.gates_total}",
                    "promoter": s.promoter_pct,
                    "fii": s.fii_pct,
                    "dii": s.dii_pct,
                    "dii_chg": s.dii_change_qoq,
                    "rev_yoy": s.revenue_growth_yoy,
                    "pat_yoy": s.pat_growth_yoy,
                    "name": r.name,
                }
            )

    if args.csv:
        path = Path(args.csv)
        with path.open("w", newline="", encoding="utf-8") as fh:
            if not export_rows:
                fh.write("no_results\n")
            else:
                keys = list(export_rows[0].keys())
                w = csv.DictWriter(fh, fieldnames=keys)
                w.writeheader()
                w.writerows(export_rows)
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
