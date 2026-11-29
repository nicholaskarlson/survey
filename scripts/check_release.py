#!/usr/bin/env python3
"""Independent public allowlist, source identity and design integrity gate."""
import collections
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {
    ".gitignore", ".github/workflows/verify.yml", "CITATION.cff",
    "DATA_QUALITY.md", "LICENSE-CODE", "LICENSES.md", "README.md",
    "RELEASE_FILES.json", "SOURCE.md", "UNIT_MAP.md",
    "data/DICTIONARY.csv", "data/SHA256SUMS.txt",
    "data/NHANES_FIELDS.md",
    "docs/.nojekyll", "docs/index.html",
    "examples/base_r.R", "examples/numpy_route.py",
    "examples/stdlib_route.py", "expected/unit01.json", "expected/nhanes.json",
    "requirements-local.txt", "scripts/check_release.py",
    "scripts/refusal_tests.py", "scripts/verify.py",
    "scripts/verify_real.py",
}


def read(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def check():
    release = json.loads((ROOT / "RELEASE_FILES.json").read_text())
    hashes = release["data_sha256"]
    assert release["version"] == "0.2.0-development"
    assert release["world"] == "Tonmick World v1.0.0"
    assert len(hashes) == 12 and len(release["fields"]) == 10
    assert set(release["fields"]) == set(hashes) - {
        "data/real/nhanes_2021_2023/raw/DEMO_L.xpt",
        "data/real/nhanes_2021_2023/raw/DPQ_L.xpt"}
    assert all(name.startswith(("data/anchor/", "data/population/", "data/real/nhanes_2021_2023/")) for name in hashes)
    expected_paths = ALLOWED | set(hashes)
    actual = set()
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        if any(part in (".git", ".venv", "__pycache__") for part in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError("symlink in public tree")
        if path.is_file():
            actual.add(relative.as_posix())
    assert actual == expected_paths, ("public release allowlist", sorted(actual ^ expected_paths))
    sums = (ROOT / "data/SHA256SUMS.txt").read_text().splitlines()
    assert sums == [f"{hashes[name]}  {name.removeprefix('data/')}" for name in sorted(hashes)], "SHA256SUMS differs"
    dictionary = read("data/DICTIONARY.csv")
    assert len(dictionary) == sum(len(f) for f in release["fields"].values())
    assert {(r["file"], r["variable"]) for r in dictionary} == {
        (name, field) for name, fields in release["fields"].items() for field in fields}
    for name, expected_hash in hashes.items():
        path = ROOT / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash, ("source hash mismatch", name)
        if name in release["fields"]:
            with path.open(newline="", encoding="utf-8") as stream:
                assert next(csv.reader(stream)) == release["fields"][name], ("columns changed", name)
    frame = read("data/population/frame_c1.csv")
    colleges = read("data/population/colleges.csv")
    totals = read("data/population/registry_totals_c1.csv")
    design = read("data/anchor/design_colleges.csv")
    pairs = read("data/anchor/design_joint_pi.csv")
    people = read("data/anchor/participants.csv")
    baseline = read("data/anchor/baseline.csv")
    registry = read("data/anchor/registry.csv")
    def ids(rows, key):
        result = [r[key] for r in rows]
        assert len(result) == len(set(result)), ("duplicate ID", key)
        return set(result)
    frame_ids = ids(frame, "student_id")
    invited_ids = ids(people, "student_id")
    answered_ids = ids(baseline, "student_id")
    assert len(frame) == 63168 and len(colleges) == len(totals) == len(design) == 40
    assert len(pairs) == 180 and len(people) == 1600 and len(baseline) == len(registry) == 1219
    assert invited_ids <= frame_ids and answered_ids <= invited_ids
    assert ids(registry, "student_id") == answered_ids
    assert {r["student_id"] for r in people if r["responded_baseline"] == "1"} == answered_ids
    follow = read("data/anchor/followup_long.csv")
    assert len(follow) == 3657
    assert {(r["student_id"], r["wave_month"]) for r in follow} == {
        (id_, month) for id_ in answered_ids for month in ("3", "6", "12")}
    assert sum(r["part_time"] == "1" for r in frame) == 15227
    assert sum(int(r["withdrawn_12"]) for r in totals) == 9190
    assert sum(int(r["transferred_12"]) for r in totals) == 1980
    assert collections.Counter(r["region"] for r in design if r["selected_c1"] == "1") == {
        "North": 4, "East": 4, "South": 4, "West": 4}
    assert sum(r["certainty"] == "1" for r in design) == 2
    assert collections.Counter((r["college_id"], r["part_time"]) for r in people) == {
        (r["college_id"], part): count for r in design if r["selected_c1"] == "1"
        for part, count in (("1", 40), ("0", 60))}
    for region in ("North", "East", "South", "West"):
        group = [r for r in design if r["region"] == region]
        assert abs(sum(float(r["pi_college"]) for r in group) - 4) < 1e-7
        joint = [r for r in pairs if r["region"] == region]
        assert len(joint) == 45 and len({frozenset((r["college_a"], r["college_b"])) for r in joint}) == 45
        assert all(float(r["pi_joint"]) > 0 for r in joint)
        for college in group:
            marginal = sum(float(r["pi_joint"]) for r in joint
                           if college["college_id"] in (r["college_a"], r["college_b"]))
            assert abs(marginal - 3 * float(college["pi_college"])) < 5e-8
    print("BOOK15_PUBLIC_RELEASE_OK files=12 synthetic=9 nhanes=3 frame=63168 invited=1600 respondents=1219")


if __name__ == "__main__":
    try:
        check()
    except (AssertionError, ValueError, OSError, KeyError, csv.Error) as error:
        raise SystemExit(f"BOOK15_PUBLIC_RELEASE_REFUSED: {error}")
