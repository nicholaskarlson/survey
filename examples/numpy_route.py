"""Independent vectorized NumPy calculation of the same declared target."""
import csv
import numpy as np


def read(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def compute(root):
    data = root / "data"
    frame = read(data / "population/frame_c1.csv")
    design = read(data / "anchor/design_colleges.csv")
    pairs = read(data / "anchor/design_joint_pi.csv")
    invitations = read(data / "anchor/participants.csv")
    college_ids = np.array([r["college_id"] for r in frame])
    is_pt = np.array([int(r["part_time"]) for r in frame], dtype=np.int64)
    ids, inverse = np.unique(college_ids, return_inverse=True)
    college_pt = dict(zip(ids.tolist(), np.bincount(inverse, weights=is_pt).astype(np.int64).tolist()))
    chosen = [r for r in design if int(r["selected_c1"]) == 1]
    keys = [r["college_id"] for r in chosen]
    region = np.array([r["region"] for r in chosen])
    p = np.array([float(r["pi_college"]) for r in chosen])
    y = np.array([college_pt[k] for k in keys], dtype=float)
    joint = {(r["region"], r["college_a"], r["college_b"]): float(r["pi_joint"]) for r in pairs}
    mat = np.ones((len(chosen), len(chosen)), dtype=float)
    for i in range(len(chosen)):
        for j in range(i + 1, len(chosen)):
            if region[i] == region[j]:
                mat[i, j] = mat[j, i] = joint.get((region[i], keys[i], keys[j]), joint.get((region[i], keys[j], keys[i]), float("nan")))
    assert np.isfinite(mat).all()
    upper = np.triu(np.ones(mat.shape, dtype=bool), 1) & (region[:, None] == region[None, :])
    ratio = y / p
    coef = (np.outer(p, p) - mat) / mat
    variance = float(np.sum((coef * (ratio[:, None] - ratio[None, :]) ** 2)[upper]))
    total = float(np.sum(ratio))
    invited_pt = int(np.count_nonzero(np.array([r["part_time"] == "1" for r in invitations])))
    responded = np.array([r["responded_baseline"] == "1" for r in invitations])
    pt = np.array([r["part_time"] == "1" for r in invitations])
    respondent_pt = int(np.count_nonzero(pt & responded))
    n = is_pt.size
    true_pt = int(np.sum(is_pt))
    return {"population_n": n, "population_part_time": true_pt, "invited_n": len(invitations), "invited_part_time": invited_pt,
            "respondents_n": int(np.count_nonzero(responded)), "respondents_part_time": respondent_pt,
            "selected_colleges": len(chosen), "certainty_colleges": int(np.count_nonzero([r["certainty"] == "1" for r in chosen])),
            "population_share": true_pt / n, "invited_share": invited_pt / len(invitations),
            "respondent_share": respondent_pt / int(np.count_nonzero(responded)),
            "ht_part_time_total": total, "ht_share": total / n,
            "syg_variance_total": variance, "design_se_share": float(np.sqrt(variance)) / n,
            "observed_gap_share": (total - true_pt) / n}
