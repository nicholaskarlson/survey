#!/usr/bin/env python3
"""Recompute real NHANES complete-case adult and sparse subgroup screens."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
import numpy as np
from check_release import check

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/real/nhanes_2021_2023/derived/nhanes_2021_2023_design_dpq.csv"


def scalar(rows, domain):
    selected = [r for r in rows if domain(r)]
    den = math.fsum(float(r["WTMEC2YR"]) for r in selected)
    point = math.fsum(float(r["WTMEC2YR"]) * float(r["phq9_ge_10"]) for r in selected) / den
    psus = defaultdict(float)
    for r in rows:
        key = (int(r["SDMVSTRA"]), int(r["SDMVPSU"]))
        psus[key] += float(r["WTMEC2YR"]) * (float(r["phq9_ge_10"]) - point) / den if domain(r) else 0
    groups = defaultdict(list)
    for (h, _), score in psus.items(): groups[h].append(score)
    assert len(groups) == 15 and all(len(v) == 2 for v in groups.values())
    se = math.sqrt(math.fsum((v[0] - v[1]) ** 2 for v in groups.values()))
    positives = sum(float(r["phq9_ge_10"]) for r in selected)
    return dict(n=len(selected), positives=int(positives), share=point, se=se)


def vector(rows, domain):
    mask = np.fromiter((domain(r) for r in rows), dtype=bool)
    weight = np.fromiter((float(r["WTMEC2YR"]) for r in rows), dtype=float)
    y = np.fromiter((float(r["phq9_ge_10"]) if mask[i] else 0 for i, r in enumerate(rows)), dtype=float)
    h = np.fromiter((int(r["SDMVSTRA"]) for r in rows), dtype=int)
    a = np.fromiter((int(r["SDMVPSU"]) for r in rows), dtype=int)
    den = np.sum(weight[mask]); point = float(np.dot(weight[mask], y[mask]) / den)
    residual = weight * mask * (y - point) / den
    groups = sorted(set(zip(h, a)))
    assert len(groups) == 30
    totals = {(hi, ai): float(np.sum(residual[(h == hi) & (a == ai)])) for hi, ai in groups}
    se = math.sqrt(sum((totals[hi, 1] - totals[hi, 2]) ** 2 for hi in sorted(set(h))))
    return dict(n=int(mask.sum()), positives=int(y[mask].sum()), share=point, se=se)


def main():
    check()
    with DATA.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 11933 and len({r["SEQN"] for r in rows}) == len(rows)
    expected = json.loads((ROOT / "expected/nhanes.json").read_text())
    domains = {
        "adult_complete": lambda r: r["domain_primary_adult_phq9"] == "1",
        "coded_male_80_plus": lambda r: r["domain_primary_adult_phq9"] == "1" and
            float(r["RIDAGEYR"]) >= 80 and r["RIAGENDR"] == "1",
    }
    for label, predicate in domains.items():
        left, right, target = scalar(rows, predicate), vector(rows, predicate), expected[label]
        for key in ("n", "positives", "share", "se"):
            assert math.isclose(left[key], target[key], rel_tol=1e-9, abs_tol=1e-9), (label, key, "expected")
            assert math.isclose(left[key], right[key], rel_tol=1e-9, abs_tol=1e-9), (label, key, "NumPy")
    assert expected["coded_male_80_plus"]["positives"] == 9
    print("BOOK15_PUBLIC_NHANES_OK routes=2 rows=11933 adult=5455 sparse_positives=9")


if __name__ == "__main__":
    try: main()
    except (AssertionError, ValueError, OSError, KeyError, csv.Error) as error:
        raise SystemExit(f"BOOK15_PUBLIC_NHANES_REFUSED: {error}")
