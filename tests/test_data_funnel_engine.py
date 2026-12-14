import json

from data_funnel_engine import compute_funnel
from data_funnel_engine.cli import main

STEPS = ["view", "signup", "activate", "pay"]
EVENTS = [
    {"user": "a", "step": "view", "ts": 0},
    {"user": "a", "step": "signup", "ts": 10},
    {"user": "a", "step": "activate", "ts": 70},
    {"user": "a", "step": "pay", "ts": 130},
    {"user": "b", "step": "view", "ts": 0},
    {"user": "b", "step": "signup", "ts": 20},
    {"user": "c", "step": "view", "ts": 5},
]


def test_funnel_math():
    report = compute_funnel(EVENTS, STEPS)
    assert [s["users"] for s in report["steps"]] == [3, 2, 1, 1]
    assert report["overall_conversion"] == round(1 / 3, 4)
    activate = report["steps"][2]
    assert activate["median_latency_seconds"] == 60
    assert activate["dropoff_from_previous"] == 0.5


def test_cli(tmp_path, capsys):
    events = tmp_path / "e.jsonl"
    events.write_text("\n".join(json.dumps(e) for e in EVENTS))
    assert main([str(events), "--steps", "view,signup,activate,pay", "--format", "json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["completed_users"] == 1
