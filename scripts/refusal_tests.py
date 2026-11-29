#!/usr/bin/env python3
"""Negative tests use a disposable copy and leave release bytes untouched."""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]


def call(root):
    return subprocess.run([sys.executable, str(root / "scripts/verify.py")],
                          capture_output=True, text=True)


with tempfile.TemporaryDirectory() as temp:
    copy = pathlib.Path(temp) / "public"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
    assert call(copy).returncode == 0
    data = copy / "data/anchor/design_joint_pi.csv"
    original = data.read_bytes()
    data.write_bytes(original.replace(b"0.68244354", b"0.68244355", 1))
    bad = call(copy)
    assert bad.returncode and "source hash mismatch" in bad.stderr
    data.write_bytes(original)
    real = copy / "data/real/nhanes_2021_2023/derived/nhanes_2021_2023_design_dpq.csv"
    original_real = real.read_bytes()
    real.write_bytes(original_real + b"\n")
    bad = subprocess.run([sys.executable, str(copy / "scripts/verify_real.py")],
                         capture_output=True, text=True)
    assert bad.returncode and "source hash mismatch" in bad.stderr
    real.write_bytes(original_real)
    follow = copy / "data/anchor/followup_long.csv"
    original_follow = follow.read_bytes()
    follow.write_bytes(original_follow + b"\n")
    bad = subprocess.run([sys.executable, str(copy / "scripts/check_release.py")],
                         capture_output=True, text=True)
    assert bad.returncode and "source hash mismatch" in bad.stderr
    follow.write_bytes(original_follow)
    expected = copy / "expected/unit01.json"
    record = json.loads(expected.read_text())
    record["values"]["ht_share"] += 0.01
    expected.write_text(json.dumps(record))
    bad = call(copy)
    assert bad.returncode and "ht_share" in bad.stderr
    expected.unlink()
    extra = copy / "private.txt"
    extra.write_text("not on release allowlist")
    bad = subprocess.run([sys.executable, str(copy / "scripts/check_release.py")],
                         capture_output=True, text=True)
    assert bad.returncode and "allowlist" in bad.stderr
print("BOOK15_PUBLIC_REFUSALS_OK synthetic real followup estimate allowlist")
