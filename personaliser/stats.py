"""Compare reply rates of the personalised vs the generic campaign."""
from __future__ import annotations

import math


def two_proportion_z(r1: int, n1: int, r2: int, n2: int) -> tuple[float, float]:
    """Return (z, two-sided p-value) for reply rate r1/n1 vs r2/n2."""
    if min(n1, n2) == 0:
        return 0.0, 1.0
    p = (r1 + r2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (r1 / n1 - r2 / n2) / se
    pval = math.erfc(abs(z) / math.sqrt(2))
    return z, pval


def report(a: dict, b: dict) -> str:
    """a/b: {'name', 'sent', 'replies'}"""
    ra = a["replies"] / a["sent"] if a["sent"] else 0
    rb = b["replies"] / b["sent"] if b["sent"] else 0
    z, p = two_proportion_z(a["replies"], a["sent"], b["replies"], b["sent"])
    lift = (ra / rb - 1) * 100 if rb else float("nan")
    verdict = "significant at 95%" if p < 0.05 else "not significant yet; keep sending"
    return (f"{a['name']}: {a['replies']}/{a['sent']} replies = {ra:.1%}\n"
            f"{b['name']}: {b['replies']}/{b['sent']} replies = {rb:.1%}\n"
            f"Lift: {lift:+.0f}%  z={z:.2f}  p={p:.3f}  ({verdict})")
