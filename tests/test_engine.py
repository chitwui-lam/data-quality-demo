import pandas as pd

from data_quality_demo.engine import run_checks, summarize


def test_detects_duplicates_nulls_range_and_enum():
    df = pd.DataFrame(
        {
            "order_id": ["A", "A", "B"],
            "order_date": ["2026-01-01", "2026-01-02", None],
            "customer_id": ["C1", None, "C2"],
            "amount_hkd": [10, 20, 999999],
            "status": ["paid", "pending", "shipped"],
        }
    )
    rules = {
        "key": "order_id",
        "required_columns": list(df.columns),
        "null_rate_max": {"customer_id": 0.0, "order_date": 0.0},
        "ranges": {"amount_hkd": {"min": 0, "max": 1000}},
        "enums": {"status": ["paid", "pending", "cancelled", "refunded"]},
        "soft": {"pending_share_max": 0.1},
    }
    report = summarize(run_checks(df, rules))
    assert report["ok"] is False
    rules_hit = {f["rule"] for f in report["findings"] if f["severity"] == "hard"}
    assert "unique_key" in rules_hit
    assert "null_rate_max" in rules_hit
    assert "value_range" in rules_hit
    assert "enum_domain" in rules_hit
