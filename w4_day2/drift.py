"""Week 4 · Day-2 operations: detect quality drift between weekly eval runs and decide whether to roll back."""
from __future__ import annotations

from w3_eval_rigour.stats import regression


def check(history: list[dict], max_drop: float = 0.05) -> dict:
    """history: [{"week": "2026-W49", "passed": 92, "n": 100}, ...] oldest first."""
    if len(history) < 2:
        return {"action": "collect more data"}
    a, b = history[-2], history[-1]
    r = regression(a["passed"], a["n"], b["passed"], b["n"])
    drop = -r["delta"]
    action = "roll back to the last good release" if r["significant_drop"] or drop > max_drop else "keep"
    return {"from": a["week"], "to": b["week"], "drop": round(drop, 4), "z": r["z"], "action": action}
