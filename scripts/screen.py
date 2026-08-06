#!/usr/bin/env python3
"""CLI for NiveshLens screens."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(ROOT))

from app.models import ScreenRequest, StrategyType  # noqa: E402
from app.screener import run_screen  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="NiveshLens Institutional NSE stock framework screener")
    parser.add_argument(
        "strategy",
        choices=[s.value for s in StrategyType],
        help="buy_hold | multibagger | swing",
    )
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--min-score", type=float, default=60)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--json", action="store_true", help="Print full JSON payload")
    args = parser.parse_args()

    response = run_screen(
        ScreenRequest(
            strategy=StrategyType(args.strategy),
            limit=args.limit,
            min_score=args.min_score,
            refresh=args.refresh,
        )
    )

    if args.json:
        print(response.model_dump_json(indent=2))
        return

    print(f"{response.strategy.title} · {response.strategy.horizon}")
    print(f"Universe {response.universe_size} · evaluated {response.screened}")
    print("-" * 72)
    for row in response.results:
        m = row.metrics
        print(
            f"{row.rank:>2}. {m.symbol:<12} {row.score.total:>5.1f}  "
            f"PE={m.pe or '—'}  ROE={m.roe or '—'}  {row.verdict}"
        )
        if row.score.reasons:
            print(f"    · " + " · ".join(row.score.reasons))
    print("-" * 72)
    print(response.disclaimer)


if __name__ == "__main__":
    main()
