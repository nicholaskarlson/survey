"""Scalar standard-library route: finite-population part-time share."""
import collections
import csv
import math


def read(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def compute(root):
    data = root / "data"
    frame = read(data / "population/frame_c1.csv")
    design = read(data / "anchor/design_colleges.csv")
    pairs = read(data / "anchor/design_joint_pi.csv")
    people = read(data / "anchor/participants.csv")
    by_college = collections.Counter()
    for row in frame:
        if row["part_time"] == "1":
            by_college[row["college_id"]] += 1
    pi = {r["college_id"]: float(r["pi_college"]) for r in design}
    selected = [r for r in design if r["selected_c1"] == "1"]
    joint = {(r["region"], frozenset((r["college_a"], r["college_b"]))): float(r["pi_joint"]) for r in pairs}
    invitations = collections.Counter((r["college_id"], r["part_time"]) for r in people)
    for r in selected:
        college = r["college_id"]
        assert invitations[college, "1"] == 40 and invitations[college, "0"] == 60
        part = by_college[college]
        full = sum(f["college_id"] == college for f in frame) - part
        assert part >= 40 and full >= 60
        for person in people:
            if person["college_id"] == college:
                exact = (40 / part) if person["part_time"] == "1" else (60 / full)
                assert abs(float(person["pi_within"]) - exact) < 5.1e-9
    assert len(selected) == 16 and sum(r["certainty"] == "1" for r in selected) == 2
    total_hat = math.fsum(by_college[r["college_id"]] / pi[r["college_id"]] for r in selected)
    variance_terms = []
    for index, left in enumerate(selected):
        for right in selected[index + 1:]:
            if left["region"] != right["region"]:
                continue
            a, b = left["college_id"], right["college_id"]
            pij = joint[left["region"], frozenset((a, b))]
            factor = (pi[a] * pi[b] - pij) / pij
            assert factor > -1e-7, (a, b, factor)
            variance_terms.append(factor * (by_college[a] / pi[a] - by_college[b] / pi[b]) ** 2)
    variance = math.fsum(variance_terms)
    n = len(frame)
    truth = sum(by_college.values())
    invited_pt = sum(r["part_time"] == "1" for r in people)
    respondents = [r for r in people if r["responded_baseline"] == "1"]
    respondent_pt = sum(r["part_time"] == "1" for r in respondents)
    return {"population_n": n, "population_part_time": truth, "invited_n": len(people), "invited_part_time": invited_pt,
            "respondents_n": len(respondents), "respondents_part_time": respondent_pt,
            "selected_colleges": len(selected), "certainty_colleges": 2,
            "population_share": truth / n, "invited_share": invited_pt / len(people),
            "respondent_share": respondent_pt / len(respondents),
            "ht_part_time_total": total_hat, "ht_share": total_hat / n,
            "syg_variance_total": variance, "design_se_share": math.sqrt(variance) / n,
            "observed_gap_share": (total_hat - truth) / n}
