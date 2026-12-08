"""Week 3 · Eval rigour: how many cases you need, how sure you are, and whether your AI judge agrees with humans."""
from __future__ import annotations

import math
from collections import Counter

Z = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}


def sample_size(p: float = 0.5, margin: float = 0.05, confidence: float = 0.95) -> int:
    """Cases needed to estimate a pass rate within +/- margin. p=0.5 is the safe worst case."""
    z = Z[confidence]
    return math.ceil(z * z * p * (1 - p) / (margin * margin))


def wilson(passed: int, n: int, confidence: float = 0.95) -> tuple[float, float]:
    """Wilson score interval for a pass rate; honest even for small n."""
    if n == 0:
        return 0.0, 1.0
    z = Z[confidence]
    ph = passed / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def cohen_kappa(a: list, b: list) -> float:
    """Agreement between two raters (two humans, or human vs AI judge) beyond chance."""
    assert len(a) == len(b) and a
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def judge_report(human: list[str], judge: list[str]) -> dict:
    """Confusion matrix and kappa for an LLM-as-judge against human PASS/FAIL labels."""
    pairs = Counter(zip(human, judge))
    tp, tn = pairs[("PASS", "PASS")], pairs[("FAIL", "FAIL")]
    fp, fn = pairs[("FAIL", "PASS")], pairs[("PASS", "FAIL")]
    k = cohen_kappa(human, judge)
    return {"agreement": (tp + tn) / len(human), "kappa": round(k, 3), "judge_too_lenient": fp, "judge_too_strict": fn,
            "verdict": "usable" if k >= 0.6 and fp <= max(1, len(human) // 20) else "recalibrate the judge prompt"}


def regression(pass_a: int, n_a: int, pass_b: int, n_b: int) -> dict:
    """Two-proportion z-test: is release B really worse than A, or is it noise?"""
    pa, pb = pass_a / n_a, pass_b / n_b
    p = (pass_a + pass_b) / (n_a + n_b)
    se = math.sqrt(p * (1 - p) * (1 / n_a + 1 / n_b)) or 1e-9
    z = (pb - pa) / se
    return {"delta": round(pb - pa, 4), "z": round(z, 3), "significant_drop": z < -1.96}
