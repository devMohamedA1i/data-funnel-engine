"""CLI for data-funnel-engine."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import compute_funnel


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-funnel-engine", description="Compute conversion funnels from event logs."
    )
    p.add_argument("events", nargs="?", default="-", type=Path)
    p.add_argument("--steps", required=True, help="comma-separated step names in order")
    p.add_argument("--user", default="user")
    p.add_argument("--step-field", default="step")
    p.add_argument("--ts", default="ts")
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if str(args.events) == "-" else args.events.read_text(encoding="utf-8")
        )
        events = [json.loads(line) for line in text.splitlines() if line.strip()]
        steps = [s.strip() for s in args.steps.split(",") if s.strip()]
        report = compute_funnel(
            events, steps, user_field=args.user, step_field=args.step_field, ts_field=args.ts
        )
        if args.format == "json":
            print(json.dumps(report, indent=2))
        else:
            for row in report["steps"]:
                print(
                    f"{row['step']}: users={row['users']} "
                    f"conversion={row['conversion_from_previous']} "
                    f"median_latency={row['median_latency_seconds']}"
                )
            print(f"overall_conversion={report['overall_conversion']}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
