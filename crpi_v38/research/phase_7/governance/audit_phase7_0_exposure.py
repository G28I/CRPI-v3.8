"""
audit_phase7_0_exposure.py
Phase 7.0: Programmatic Dataset Governance, IP & Repository Exposure Audit.
"""

import json
import subprocess
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "governance"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run_cmd(args):
    res = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    return res.stdout.strip()


def audit():
    tracked = run_cmd(["git", "ls-files"]).splitlines()
    rows = []

    raw_files = sorted((ROOT / "Data").glob("*"))
    for p in raw_files:
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        is_tracked = rel in tracked
        row_count = None
        if p.suffix.lower() == ".csv":
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                row_count = max(0, sum(1 for _ in f) - 1)
        rows.append({
            "artifact_path": rel,
            "layer": "Raw Competition Dataset / Document",
            "git_tracked": is_tracked,
            "size_bytes": p.stat().st_size,
            "record_count": row_count if row_count is not None else "N/A",
            "origin": "Rajasthan Royals — SupeRR Selector Season 2 (Unstop)",
            "redistribution_rights": "UNRESOLVED / PROPRIETARY CLAIMED",
            "exposure_risk": "CRITICAL (Public GitHub `main`)" if is_tracked else "LOCAL ONLY",
            "recommended_action": "Make repo PRIVATE or remove from public git history per owner authorization; do not push new derivatives",
        })

    # Processed parquets
    for p in sorted((ROOT / "crpi_v38" / "data" / "processed").glob("*.parquet")):
        rel = p.relative_to(ROOT).as_posix()
        is_tracked = rel in tracked
        df = pd.read_parquet(p)
        rows.append({
            "artifact_path": rel,
            "layer": "Processed Delivery-Level Parquet",
            "git_tracked": is_tracked,
            "size_bytes": p.stat().st_size,
            "record_count": len(df),
            "origin": "Derived directly from Data/*.csv via ETL & Pressure Engine",
            "redistribution_rights": "UNRESOLVED (Derivative of proprietary dataset)",
            "exposure_risk": "HIGH (Public GitHub `main`)" if is_tracked else "LOCAL ONLY",
            "recommended_action": "Exclude derived parquets from VCS (.gitignore); regenerate deterministically from local data",
        })

    # Embedded dashboard datasets and HTML
    for rel in [
        "crpi_v38/outputs/final_submission/dashboard/dashboard_data.json",
        "crpi_v38/outputs/final_submission/dashboard/dashboard_data.js",
        "crpi_v38/outputs/final_submission/dashboard/index.html",
    ]:
        p = ROOT / rel
        if p.exists():
            rows.append({
                "artifact_path": rel,
                "layer": "Embedded Dashboard Derivative",
                "git_tracked": rel in tracked,
                "size_bytes": p.stat().st_size,
                "record_count": 270,
                "origin": "Aggregated player metrics derived from Data/*.csv + Model C/Bootstrap",
                "redistribution_rights": "UNRESOLVED (Contains derived proprietary stats)",
                "exposure_risk": "MEDIUM-HIGH (Public GitHub `main`)" if rel in tracked else "LOCAL ONLY",
                "recommended_action": "Hold any updated competition-derived dashboard JSON in private/restricted channel",
            })

    # Player dossiers
    dossiers = sorted((ROOT / "crpi_v38" / "outputs" / "final_submission" / "player_dossiers").glob("*.md"))
    doss_tracked = sum(1 for d in dossiers if d.relative_to(ROOT).as_posix() in tracked)
    rows.append({
        "artifact_path": "crpi_v38/outputs/final_submission/player_dossiers/*.md",
        "layer": f"Player Evidence Dossiers ({len(dossiers)} files)",
        "git_tracked": doss_tracked > 0,
        "size_bytes": sum(d.stat().st_size for d in dossiers),
        "record_count": len(dossiers),
        "origin": "Player-level competition performance summaries derived from Data/*.csv",
        "redistribution_rights": "UNRESOLVED (Derived analytical reports)",
        "exposure_risk": "MEDIUM (Public GitHub `main`)" if doss_tracked > 0 else "LOCAL ONLY",
        "recommended_action": "Preserve historically on main as immutable submission; keep private if visibility restricted",
    })

    # Competition branding & PDF
    pdf_p = ROOT / "Data" / "Round 1 Problem Statement _ SupeRR Selector Season 2.docx.pdf"
    if pdf_p.exists():
        rows.append({
            "artifact_path": "CRPI_v3_8_Master_Methodology_Report.pdf & Problem Statement PDF",
            "layer": "Competition Branding & Submission Report",
            "git_tracked": True,
            "size_bytes": pdf_p.stat().st_size,
            "record_count": "N/A",
            "origin": "Rajasthan Royals / Unstop branding & authored methodology PDF",
            "redistribution_rights": "Restricted Third-Party Brand Assets (RR Logo / Problem Statement)",
            "exposure_risk": "MEDIUM (Public GitHub `main`)",
            "recommended_action": "Include proper non-endorsement disclaimer; do not redistribute official RR prompt PDF",
        })

    # Tracked bytecode & local path leaks
    pyc_files = [t for t in tracked if t.endswith(".pyc")]
    rows.append({
        "artifact_path": "crpi_v38/**/__pycache__/*.pyc",
        "layer": f"Compiled Python Bytecode ({len(pyc_files)} files)",
        "git_tracked": len(pyc_files) > 0,
        "size_bytes": sum((ROOT / f).stat().st_size for f in pyc_files if (ROOT / f).exists()),
        "record_count": len(pyc_files),
        "origin": "Local Python 3.13/3.14 & pytest cache artifacts",
        "redistribution_rights": "Internal Build Artifact",
        "exposure_risk": "LOW (Repo hygiene / CRPI-09)",
        "recommended_action": "Untrack all *.pyc via git rm --cached on Phase 7 branch and add __pycache__/ to .gitignore",
    })

    # Root prompt dumps & temp files
    temp_tracked = [t for t in tracked if "scratch" in t or "user_request" in t]
    rows.append({
        "artifact_path": "scratch/*, scratch_*.txt, full_user_request_10.txt, latest_user_request.txt",
        "layer": f"Temporary Scratch & Prompt Files ({len(temp_tracked)} files)",
        "git_tracked": len(temp_tracked) > 0,
        "size_bytes": sum((ROOT / f).stat().st_size for f in temp_tracked if (ROOT / f).exists()),
        "record_count": len(temp_tracked),
        "origin": "Development session prompt captures & one-off scratch scripts",
        "redistribution_rights": "Internal Dev Artifact",
        "exposure_risk": "LOW (Repo hygiene / CRPI-09)",
        "recommended_action": "Ignore scratch/ and clean untracked temp clutter safely on Phase 7 branch",
    })

    df_out = pd.DataFrame(rows)
    df_out.to_csv(OUT_DIR / "DATA_GOVERNANCE_REGISTER.csv", index=False)

    summary = {
        "total_tracked_files_main": len(tracked),
        "tracked_pyc_count": len(pyc_files),
        "tracked_scratch_count": len(temp_tracked),
        "tracked_raw_csv_count": sum(1 for t in tracked if t.startswith("Data/") and t.endswith(".csv")),
        "tracked_parquet_count": sum(1 for t in tracked if t.endswith(".parquet")),
    }
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    audit()
