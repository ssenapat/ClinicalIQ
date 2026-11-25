"""Summarise ClinicalIQ telemetry events (JSON lines) into headline metrics.

Usage:  python scripts/summarize_telemetry.py [path]
Default path: backend/logs/telemetry.jsonl (written automatically when the app runs locally).
Reads the file only; no network, no extra packages.
"""
import json
import sys
from collections import Counter
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[1] / "logs" / "telemetry.jsonl"


def pct(vals, p):
    if not vals:
        return None
    vals = sorted(vals)
    return vals[min(len(vals) - 1, int(round(p / 100 * (len(vals) - 1))))]


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    if not path.exists():
        print(f"No telemetry file at {path}. Run the app and send a request first.")
        return 1
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and "event_type" in e:
            events.append(e)

    done = [e for e in events if e["event_type"] == "execution.completed"]
    failed = [e for e in events if e["event_type"] == "execution.failed"]
    timed = [e for e in failed if e.get("status") == "timeout"]
    over = [e for e in failed if e.get("status") == "budget_exceeded"]
    calls = [e for e in events if e["event_type"] == "model_call.completed"]
    tools = [e for e in events if e["event_type"].startswith("tool_call.")]

    total = len(done) + len(failed)
    print(f"file              : {path}")
    print(f"executions        : {total}")
    if total:
        print(f"success rate      : {100 * len(done) / total:.1f}%")
    print(f"degraded runs     : {sum(1 for e in done if e.get('degraded'))}")
    print(f"timeouts / budget : {len(timed)} / {len(over)}")

    d = [e["duration_ms"] for e in done if "duration_ms" in e]
    print(f"latency ms p50/p95: {pct(d, 50)} / {pct(d, 95)}")
    cost = [e.get("estimated_cost_usd") or 0 for e in done]
    print(f"cost per run mean : ${sum(cost) / max(len(cost), 1):.4f}   total: ${sum(cost):.4f}")

    print("\nmodel calls by agent:")
    by = {}
    for e in calls:
        if "duration_ms" in e:
            by.setdefault(e.get("node_name", "?"), []).append(e["duration_ms"])
    for name, v in sorted(by.items()):
        print(f"  {name:<22} n={len(v):<3} p50={pct(v, 50)} p95={pct(v, 95)}")

    tf = Counter(e.get("tool_name", "?") for e in tools if e["event_type"] == "tool_call.failed")
    print("\ntool failures:", dict(tf) or "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
