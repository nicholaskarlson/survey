#!/usr/bin/env python3
"""Change toy data and claims in a disposable copy; public gates must reject."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(root, script):
    return subprocess.run([sys.executable, str(root / "scripts" / script)],
                          capture_output=True, text=True)


with tempfile.TemporaryDirectory() as tmp:
    copy = Path(tmp) / "public"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
    assert run(copy, "check_release.py").returncode == 0
    assert run(copy, "verify_toy.py").returncode == 0
    toy = copy / "data/toy/pps_four.csv"
    original = toy.read_bytes()
    toy.write_bytes(original.replace(b"B,2,2,0,1", b"B,2,9,0,1"))
    bad = run(copy, "check_release.py")
    assert bad.returncode and "toy source hash mismatch" in bad.stderr
    toy.write_bytes(original)
    expected = copy / "expected/toy.json"
    original = expected.read_text()
    record = json.loads(original)
    record["metric"]["F7"]["wor_variance"] += 1
    expected.write_text(json.dumps(record))
    bad = run(copy, "verify_toy.py")
    assert bad.returncode and "printed metric" in bad.stderr
    record = json.loads(original)
    record["claim_boundary"]["F11"] = "probability-design SE allowed"
    expected.write_text(json.dumps(record))
    bad = run(copy, "verify_toy.py")
    assert bad.returncode and "claim boundary" in bad.stderr
    expected.write_text(original)
    extra = copy / "data/toy/hidden_truth.csv"
    extra.write_text("not allowed\n")
    bad = run(copy, "check_release.py")
    assert bad.returncode and "allowlist" in bad.stderr
print("BOOK15_PUBLIC_TOY_REFUSALS_OK source metric boundary extra_file")
