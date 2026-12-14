# data-funnel-engine

Computes multi-step conversion funnels from event logs with per-step drop-off rates and median inter-step latencies. A Python package for data pipelines, data quality, and analytics that runs locally, with a test suite designed to pass completely offline.

## Problem

Growth questions are funnel questions: how many users reach each step, where do they drop, and how long does each transition take? This engine answers all three from raw events.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Compute a funnel:

```bash
data-funnel-engine events.jsonl --steps view,signup,activate,pay
```

3. Or emit JSON:

```bash
data-funnel-engine events.jsonl --steps view,signup,activate,pay --format json
```

## Architecture

Each user contributes their first timestamp per step. Counts are users reaching the step (not necessarily completing earlier steps in order), conversion/drop-off compare consecutive steps, and median latency uses first-seen timestamps between adjacent steps.

## Usage

```python
from data_funnel_engine import compute_funnel

report = compute_funnel(events, ["view", "pay"])
print(report["overall_conversion"])
```

CLI flags: positional `events` (or `-`), required `--steps a,b,c`, `--user`, `--step-field`, `--ts`, and `--format {text,json}`.

## License

Apache-2.0. See [LICENSE](LICENSE).
