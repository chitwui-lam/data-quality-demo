from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

import pandas as pd


@dataclass
class Finding:
    rule: str
    severity: str  # hard | soft | info
    message: str
    detail: dict[str, Any] | None = None


def profile(df: pd.DataFrame) -> dict[str, Any]:
    cols = {}
    for col in df.columns:
        s = df[col]
        cols[col] = {
            "dtype": str(s.dtype),
            "nulls": int(s.isna().sum()),
            "null_rate": float(s.isna().mean()),
            "distinct": int(s.nunique(dropna=True)),
        }
    return {"rows": int(len(df)), "columns": cols}


def run_checks(df: pd.DataFrame, rules: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []

    required = rules.get("required_columns") or []
    missing = [c for c in required if c not in df.columns]
    if missing:
        findings.append(
            Finding(
                rule="required_columns",
                severity="hard",
                message=f"Missing required columns: {missing}",
                detail={"missing": missing},
            )
        )

    key = rules.get("key")
    if key and key in df.columns:
        dup = int(df.duplicated(subset=[key], keep=False).sum())
        if dup:
            findings.append(
                Finding(
                    rule="unique_key",
                    severity="hard",
                    message=f"Duplicate values in key `{key}` ({dup} rows involved)",
                    detail={"key": key, "rows_involved": dup},
                )
            )

    for col, max_rate in (rules.get("null_rate_max") or {}).items():
        if col not in df.columns:
            continue
        rate = float(df[col].isna().mean())
        if rate > float(max_rate):
            findings.append(
                Finding(
                    rule="null_rate_max",
                    severity="hard",
                    message=f"`{col}` null rate {rate:.1%} exceeds cap {float(max_rate):.1%}",
                    detail={"column": col, "null_rate": rate, "cap": float(max_rate)},
                )
            )

    for col, bounds in (rules.get("ranges") or {}).items():
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce")
        lo = bounds.get("min")
        hi = bounds.get("max")
        bad = series.copy()
        mask = series.notna()
        if lo is not None:
            mask &= series >= lo
        if hi is not None:
            mask &= series <= hi
        # rows that parsed but failed range, or non-null original that failed parse
        out_of_range = int((series.notna() & ~mask).sum())
        if out_of_range:
            findings.append(
                Finding(
                    rule="value_range",
                    severity="hard",
                    message=f"`{col}` has {out_of_range} values outside [{lo}, {hi}]",
                    detail={"column": col, "min": lo, "max": hi, "count": out_of_range},
                )
            )

    for col, allowed in (rules.get("enums") or {}).items():
        if col not in df.columns:
            continue
        allowed_set = set(allowed)
        bad_vals = sorted(
            {v for v in df[col].dropna().unique().tolist() if v not in allowed_set},
            key=str,
        )
        if bad_vals:
            findings.append(
                Finding(
                    rule="enum_domain",
                    severity="hard",
                    message=f"`{col}` has values outside domain: {bad_vals}",
                    detail={"column": col, "invalid": bad_vals, "allowed": list(allowed)},
                )
            )

    soft = rules.get("soft") or {}
    pending_cap = soft.get("pending_share_max")
    if pending_cap is not None and "status" in df.columns and len(df):
        share = float((df["status"] == "pending").mean())
        if share > float(pending_cap):
            findings.append(
                Finding(
                    rule="pending_share_max",
                    severity="soft",
                    message=f"Pending share {share:.1%} exceeds soft cap {float(pending_cap):.1%}",
                    detail={"share": share, "cap": float(pending_cap)},
                )
            )

    findings.append(
        Finding(
            rule="profile",
            severity="info",
            message="Dataset profiled",
            detail=profile(df),
        )
    )
    return findings


def summarize(findings: list[Finding]) -> dict[str, Any]:
    hard = [f for f in findings if f.severity == "hard"]
    soft = [f for f in findings if f.severity == "soft"]
    return {
        "ok": len(hard) == 0,
        "hard_failures": len(hard),
        "soft_warnings": len(soft),
        "findings": [asdict(f) for f in findings],
    }
