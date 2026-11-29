# Data Quality Demo

A small, **runnable** data-quality checklist for messy tabular data — the kind of ops/spreadsheet chaos an AI Solutions Analyst or Forward Deployed Engineer cleans up before automation.

Synthetic only. No company data. No credentials.

## What it shows

- Profile a CSV (row count, nulls, distincts)
- Rule checks: required columns, null rate caps, value ranges, enum domains, duplicate keys
- Machine-readable JSON report + human summary
- Exit code `1` when any hard rule fails (CI-friendly)

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
python -m data_quality_demo --input data/synthetic/orders.csv --rules rules.yaml
```

Expected: a report is printed. The bundled sample is intentionally messy, so this command exits `1` (hard-rule failures). Exit `0` only when every hard rule passes.

## Layout

```text
data/synthetic/orders.csv   # fake e-commerce-ish rows
rules.yaml                  # editable quality rules
src/data_quality_demo/      # CLI + engine
tests/                      # unit tests
```

## Why this exists

Portfolio piece for roles that turn manual reporting / spreadsheet bottlenecks into small, governed tools: clear rules, measurable fail rates, human-readable output — before you scale to Copilot / Power Platform / agent loops.

## License

MIT
