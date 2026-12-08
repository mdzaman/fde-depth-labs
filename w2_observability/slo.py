"""Week 2 · Service objectives from traces: availability, p95 latency, cost per day, eval regression.

Input: fde-day-labs traces/*.jsonl (or any export with the same fields). Output: a dict you push to
Prometheus or print in the weekly board report.
"""
from __future__ import annotations

import json
import math
import pathlib
from collections import defaultdict


def p95(xs: list[float]) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    return s[max(0, math.ceil(0.95 * len(s)) - 1)]


def summarise(runs: list[dict], price_per_1k_tokens: float = 0.0) -> dict:
    """runs: [{"ok": bool, "latency_s": float, "tokens": int, "day": "2026-12-08"}]"""
    n = len(runs)
    ok = sum(r["ok"] for r in runs)
    cost = defaultdict(float)
    for r in runs:
        cost[r["day"]] += r.get("tokens", 0) / 1000 * price_per_1k_tokens
    return {"runs": n, "availability": ok / n if n else 0.0, "p95_latency_s": p95([r["latency_s"] for r in runs]),
            "cost_per_day": dict(cost)}


def burn_rate(error_ratio: float, slo: float = 0.995) -> float:
    """How fast the error budget burns: 1.0 = exactly on budget; alert at 14.4 (1h) or 6 (6h)."""
    budget = 1 - slo
    return error_ratio / budget if budget else math.inf


def from_traces(folder: pathlib.Path) -> list[dict]:
    runs = []
    for f in pathlib.Path(folder).glob("*.jsonl"):
        spans = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        if not spans:
            continue
        t0, t1 = spans[0]["ts"], spans[-1]["ts"]
        ok = all(s.get("ok", True) for s in spans if s.get("gen_ai.operation.name") == "execute_tool")
        import datetime as dt
        runs.append({"ok": ok, "latency_s": t1 - t0, "tokens": sum(s.get("tokens", 0) for s in spans),
                     "day": dt.date.fromtimestamp(t0).isoformat()})
    return runs
