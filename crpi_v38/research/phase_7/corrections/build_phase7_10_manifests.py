"""
build_phase7_10_manifests.py
Programmatically generates:
  - PHASE_7_10_CHANGE_MANIFEST.csv (all commits & file operations from 48125b89..HEAD)
  - PHASE_7_10_ARTIFACT_MANIFEST.csv (SHA-256 & byte size inventory of Phase 7.10 deliverables)
"""

import csv
import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CORR_OUT = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10"
CORR_SRC = ROOT / "crpi_v38" / "research" / "phase_7" / "corrections"
BASE_REVIEW_SHA = "48125b89e28400474c1a86aa32b2167aeababf31"


def main():
    log_out = subprocess.check_output(
        ["git", "log", f"{BASE_REVIEW_SHA}..HEAD", "--reverse", "--pretty=format:__COMMIT__%H|%s", "--name-status"],
        cwd=str(ROOT),
        text=True,
    )
    change_rows = []
    cur_sha = ""
    cur_msg = ""
    for line in log_out.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("__COMMIT__"):
            cur_sha, cur_msg = s[len("__COMMIT__"):].split("|", 1)
            continue
        parts = s.split("\t", 1)
        if len(parts) == 2:
            status, rel_path = parts
            change_rows.append({
                "commit_sha": cur_sha,
                "commit_message": cur_msg,
                "git_status": status,
                "file_path": rel_path,
            })

    with open(CORR_OUT / "PHASE_7_10_CHANGE_MANIFEST.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["commit_sha", "commit_message", "git_status", "file_path"])
        w.writeheader()
        w.writerows(change_rows)

    artifact_paths = (
        sorted(CORR_OUT.glob("*"))
        + sorted(CORR_SRC.glob("*.py"))
        + [ROOT / "crpi_v38" / "research" / "phase_7" / "forecasting" / "chronological_forecasting.py"]
    )
    art_rows = []
    for p in artifact_paths:
        if not p.is_file() or p.name in ("PHASE_7_10_ARTIFACT_MANIFEST.csv",):
            continue
        raw = p.read_bytes()
        art_rows.append({
            "relative_path": str(p.relative_to(ROOT)).replace("\\", "/"),
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        })

    with open(CORR_OUT / "PHASE_7_10_ARTIFACT_MANIFEST.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["relative_path", "bytes", "sha256"])
        w.writeheader()
        w.writerows(art_rows)

    print(f"Wrote {len(change_rows)} change rows and {len(art_rows)} artifact checksums.")


if __name__ == "__main__":
    main()
