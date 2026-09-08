from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

from .engine import run_checks, summarize


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run synthetic data-quality checks")
    parser.add_argument("--input", required=True, help="Path to CSV")
    parser.add_argument("--rules", required=True, help="Path to rules YAML")
    parser.add_argument("--json-out", help="Optional path to write full JSON report")
    args = parser.parse_args(argv)

    df = pd.read_csv(args.input)
    rules = yaml.safe_load(Path(args.rules).read_text(encoding="utf-8"))
    report = summarize(run_checks(df, rules))

    print(f"Dataset: {rules.get('dataset', Path(args.input).name)}")
    print(f"Rows: {len(df)} | Hard failures: {report['hard_failures']} | Soft warnings: {report['soft_warnings']}")
    print("-" * 60)
    for f in report["findings"]:
        if f["severity"] == "info":
            continue
        print(f"[{f['severity'].upper()}] {f['rule']}: {f['message']}")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\nWrote {args.json_out}")

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
