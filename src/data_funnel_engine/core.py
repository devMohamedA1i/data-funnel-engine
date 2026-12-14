"""Multi-step conversion funnel computation."""

from __future__ import annotations

import statistics


def compute_funnel(events, steps, user_field="user", step_field="step", ts_field="ts"):
    first_seen = {}
    for event in events or []:
        user = str(event.get(user_field, ""))
        step = str(event.get(step_field, ""))
        if step not in steps:
            continue
        per_user = first_seen.setdefault(user, {})
        ts = event.get(ts_field)
        if step not in per_user or (ts is not None and ts < per_user[step]):
            per_user[step] = ts
    rows = []
    previous_count = None
    previous_step = None
    for step in steps:
        reached = [u for u, seen in first_seen.items() if step in seen]
        count = len(reached)
        if previous_count is None:
            conversion = 1.0
            dropoff = 0.0
        else:
            conversion = round(count / previous_count, 4) if previous_count else 0.0
            dropoff = round(1 - conversion, 4)
        latencies = []
        if previous_step is not None:
            for user in reached:
                start = first_seen[user].get(previous_step)
                end = first_seen[user].get(step)
                if start is not None and end is not None:
                    latencies.append(end - start)
        rows.append(
            {
                "step": step,
                "users": count,
                "conversion_from_previous": conversion,
                "dropoff_from_previous": dropoff,
                "median_latency_seconds": round(statistics.median(latencies), 4)
                if latencies
                else None,
            }
        )
        previous_count = count
        previous_step = step
    total = rows[0]["users"] if rows else 0
    final = rows[-1]["users"] if rows else 0
    return {
        "steps": rows,
        "overall_conversion": round(final / total, 4) if total else 0.0,
        "total_users": total,
        "completed_users": final,
    }
