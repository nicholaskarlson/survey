#!/usr/bin/env python3
"""Recompute three Book 15 constructed lessons from the public positive list."""
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples/toy"))
import start_here_scalar, start_here_numpy
import pps_scalar, pps_numpy
import nonprob_scalar, nonprob_numpy


def require(ok, message):
    if not ok:
        raise ValueError(message)


def compare(a, b, label):
    require(a.keys() == b.keys(), label + " keys differ")
    for key, x in a.items():
        y = b[key]
        if isinstance(x, str):
            require(x == y, label + " " + key)
        else:
            require(math.isfinite(float(x)) and math.isfinite(float(y)) and
                    math.isclose(float(x), float(y), rel_tol=1e-10, abs_tol=1e-10),
                    label + " " + key)


def check():
    release = json.loads((ROOT / "RELEASE_FILES.json").read_text())
    expected = json.loads((ROOT / "expected/toy.json").read_text())
    for name, digest in release["toy_sha256"].items():
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest,
                "toy source hash mismatch " + name)
    designs = (
        ("F0_F2", start_here_scalar.compute, start_here_numpy.compute, 2),
        ("F7", pps_scalar.compute, pps_numpy.compute, 3),
        ("F11", nonprob_scalar.compute, nonprob_numpy.compute, 2),
    )
    for label, scalar, array, parts in designs:
        s, n = scalar(ROOT), array(ROOT)
        require(len(s) == len(n) == parts, label + " result shape")
        compare(s[0], n[0], label + " independent route")
        for key, value in expected["metric"][label].items():
            require(math.isclose(float(s[0][key]), float(value), rel_tol=1e-10, abs_tol=1e-10),
                    label + " printed metric " + key)
        if label == "F11":
            for left, right in zip(s[1], n[1]):
                compare(left, right, "F11 cases")
            by_case = {r["case"]: r for r in s[1]}
            require(by_case["high"]["observed_mean"] == 5.5 and
                    by_case["balanced"]["observed_mean"] == 4.5 and
                    by_case["high"]["conditional_lower"] == 3.25 and
                    by_case["high"]["conditional_upper"] == 6.75 and
                    by_case["high"]["identity_error"] == 1.0 and
                    by_case["balanced"]["identity_error"] == 0.0,
                    "F11 printed cases or identity")
        if label == "F7":
            for left, right in zip(s[1], n[1]): compare(left, right, "F7 WOR rows")
            for left, right in zip(s[2], n[2]): compare(left, right, "F7 WR rows")
        if label == "F0_F2":
            for left, right in zip(s[1], n[1]): compare(left, right, "F0-F2 SRS rows")
    require(expected["claim_boundary"] == {
        "F0_F2": "constructed known frame and exact SRS, no Tonmick estimate",
        "F7": "constructed PPSWOR, no Tonmick pair chances or SE",
        "F11": "fixed selection, no probability-design SE or observed volunteer claim"},
        "toy claim boundary changed")
    print("BOOK15_PUBLIC_TOYS_OK files=4 lessons=3 scalar_numpy=checked no_new_Tonmick_rows")


if __name__ == "__main__":
    try: check()
    except (ValueError, AssertionError, OSError, KeyError) as err:
        raise SystemExit("BOOK15_PUBLIC_TOYS_REFUSED: " + str(err))
