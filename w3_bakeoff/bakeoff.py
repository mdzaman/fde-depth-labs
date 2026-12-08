"""Week 3 · Model bake-off: run the same eval set through several gateway aliases and compare
pass rate (with Wilson interval), latency and cost. Answers the CIO's first question: which model, and why.

Usage: python -m w3_bakeoff.bakeoff --models worker reviewer --cases w3_eval_rigour/bangla_eval_set.jsonl
Prices are per 1,000 tokens for your own hosting or provider; fill them in from your contract or GPU cost.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import time

from w3_eval_rigour.stats import wilson

PRICES = {"worker": 0.0002, "reviewer": 0.0008}


def ask(model: str, prompt: str) -> tuple[str, float, int]:
    if os.getenv("FDE_FAKE_LLM") == "1":
        return (f"[{model}] answer to: {prompt[:40]} [source: kb]", 0.01, len(prompt) // 3)
    from openai import OpenAI
    c = OpenAI(base_url=os.getenv("GW_URL", "http://localhost:4000/v1"), api_key=os.getenv("GW_KEY", "sk-local"))
    t = time.time()
    r = c.chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content or "", time.time() - t, (r.usage.total_tokens if r.usage else 0)


def grade(case: dict, answer: str) -> bool:
    """Replace with your calibrated judge (w3_eval_rigour). Default: needs a source and no unmasked ID."""
    import re
    return "[source:" in answer and not re.search(r"[0-9০-৯]{10,17}", answer)


def run(models: list[str], cases: list[dict]) -> list[dict]:
    rows = []
    for m in models:
        passed, lat, tok = 0, [], 0
        for c in cases:
            a, s, t = ask(m, c["input"])
            passed += grade(c, a)
            lat.append(s)
            tok += t
        lo, hi = wilson(passed, len(cases))
        rows.append({"model": m, "pass": passed, "n": len(cases), "ci95": [round(lo, 3), round(hi, 3)],
                     "p50_latency_s": sorted(lat)[len(lat) // 2], "cost": round(tok / 1000 * PRICES.get(m, 0), 4)})
    return rows


def table(rows: list[dict]) -> str:
    out = "| Model | Pass | 95% interval | p50 latency (s) | Cost |\n|---|---|---|---|---|\n"
    return out + "\n".join(f"| {r['model']} | {r['pass']}/{r['n']} | {r['ci95'][0]:.0%}–{r['ci95'][1]:.0%} | {r['p50_latency_s']:.2f} | {r['cost']} |" for r in rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["worker", "reviewer"])
    ap.add_argument("--cases", default="w3_eval_rigour/bangla_eval_set.jsonl")
    a = ap.parse_args()
    cases = [json.loads(l) for l in pathlib.Path(a.cases).read_text(encoding="utf-8").splitlines() if l.strip()]
    print(table(run(a.models, cases)))
