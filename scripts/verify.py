#!/usr/bin/env python3
"""Public three-route Unit 1 reproduction; base R is an optional local gate."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
sys.path.insert(0, str(ROOT / "scripts"))
from check_release import check
import stdlib_route
import numpy_route


def compare(expected, actual, label):
    assert set(expected) == set(actual), (label, "keys")
    for key, value in expected.items():
        other = actual[key]
        assert math.isfinite(other), (label, key, "nonfinite")
        if isinstance(value, int):
            assert value == other, (label, key, value, other)
        else:
            assert math.isclose(value, other, rel_tol=1e-11, abs_tol=2e-7), (label, key, value, other)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-r", action="store_true")
    args = parser.parse_args()
    check()
    expected = json.loads((ROOT / "expected/unit01.json").read_text())
    assert expected["target"] == "cohort1_40_colleges_part_time_at_entry_known_N"
    compare(expected["values"], stdlib_route.compute(ROOT), "scalar")
    compare(expected["values"], numpy_route.compute(ROOT), "NumPy")
    if args.base_r:
        result = subprocess.run(["Rscript", str(ROOT / "examples/base_r.R"), str(ROOT)],
                                check=True, capture_output=True, text=True)
        compare(expected["values"], json.loads(result.stdout), "base R")
    print("BOOK15_PUBLIC_SCIENCE_OK routes=" + ("3" if args.base_r else "2"))


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, ValueError, OSError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"BOOK15_PUBLIC_SCIENCE_REFUSED: {error}")
