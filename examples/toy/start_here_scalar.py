"""Exact finite-frame calculations using only Python's standard library."""
import csv
import itertools
import math
from pathlib import Path


def load_cells(path):
    with Path(path).open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 4 or [(r["school"], r["group"]) for r in rows] != [
            ("A", "PT"), ("A", "FT"), ("B", "PT"), ("B", "FT")]:
        raise ValueError("four ordered, distinct school cells required")
    cells = []
    for r in rows:
        p, n, y = (int(r[k]) for k in ("population_count", "invited_count", "outcome"))
        if p <= 0 or not 0 < n <= p or not 1 <= y <= 5:
            raise ValueError("invalid constructed cell count or outcome")
        cells.append((r["school"], r["group"], p, n, y))
    return cells


def load_frame(path):
    with Path(path).open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 6 or [r["id"] for r in rows] != [str(i) for i in range(1, 7)]:
        raise ValueError("six ordered distinct frame IDs required")
    y = [int(r["outcome"]) for r in rows]
    if y != [2, 4, 6, 8, 10, 12]:
        raise ValueError("constructed SRS frame changed")
    return y


def compute(root):
    root = Path(root)
    cells = load_cells(root / "data/toy/school_cells.csv")
    frame = load_frame(root / "data/toy/srs_six.csv")
    pop = sum(c[2] for c in cells)
    invited = sum(c[3] for c in cells)
    total = sum(c[2] * c[4] for c in cells)
    sample_total = sum(c[3] * c[4] for c in cells)
    weighted_total = sum(c[3] * (c[2] / c[3]) * c[4] for c in cells)
    N, n = len(frame), 2
    truth = sum(frame) / N
    s2 = sum((y - truth) ** 2 for y in frame) / (N - 1)
    rows = []
    for i, j in itertools.combinations(range(N), n):
        mean = (frame[i] + frame[j]) / n
        sample_s2 = ((frame[i] - mean) ** 2 + (frame[j] - mean) ** 2) / (n - 1)
        rows.append({"sample": f"{frame[i]},{frame[j]}", "mean": mean,
                     "vhat": (1 - n/N) * sample_s2 / n})
    wr_means = [(a + b) / 2 for a, b in itertools.product(frame, repeat=n)]
    design_var = sum((r["mean"] - truth) ** 2 for r in rows) / len(rows)
    summary = {
        "school_population": pop, "school_invited": invited,
        "school_total": total, "school_truth": total/pop,
        "school_unweighted": sample_total/invited,
        "school_weighted": weighted_total/pop,
        "srs_N": N, "srs_n": n, "srs_samples": len(rows), "srs_ordered_wr": len(wr_means),
        "srs_unit_appearances": sum(1 for i,j in itertools.combinations(range(N),n)
                                    if i==0 or j==0),
        "specific_pair_appearances": sum(1 for i,j in itertools.combinations(range(N),n)
                                         if i==0 and j==1),
        "srs_total": sum(frame), "srs_truth": truth, "srs_S2": s2,
        "srs_sigma2": sum((y-truth)**2 for y in frame)/N,
        "pi": n/N, "pair_pi": n*(n-1)/(N*(N-1)),
        "pair_cov": n*(n-1)/(N*(N-1))-(n/N)**2,
        "mean_of_means": sum(r["mean"] for r in rows)/len(rows),
        "design_var": design_var,
        "formula_var": (1-n/N)*s2/n,
        "mean_vhat": sum(r["vhat"] for r in rows)/len(rows),
        "design_sd": math.sqrt(design_var),
        "mean_se": sum(math.sqrt(r["vhat"]) for r in rows)/len(rows),
        "wr_mean": sum(wr_means)/len(wr_means),
        "wr_var": sum((x-truth)**2 for x in wr_means)/len(wr_means),
        "wr_formula_var": (sum((y-truth)**2 for y in frame)/N)/n,
        "example_mean": rows[4]["mean"],  # (2,12) in lexicographic combination order
        "example_s2": (frame[0]-frame[5])**2/2,
        "example_vhat": rows[4]["vhat"],
    }
    return summary, rows
