"""
generate_change_manifest.py
CRPI v3.8 — Phase 6.2.2.1: Publication Change Manifest Generator.
Computes SHA-256 checksums and exact file sizes for all changed and generated artifacts.
"""

import os
import hashlib
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
OUTPUT_DIR = BASE_DIR / "outputs" / "final_submission" / "phase_6_2_2_1"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def compute_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def main():
    final_sub_dir = BASE_DIR / "outputs" / "final_submission"

    files_to_track = [
        ("player_dossiers/BAT_01_Matthew_Wade.md", "Player Evidence Dossier", "Updated Sections 5 and 9 to clarify pressure variable Q, Q >= 70 crisis balls (208), Q < 70 finisher baseline balls (194), and 402 total balls faced."),
        ("CRPI_V3_8_MASTER_FINAL_REPORT.md", "Master Methodology Report", "Verified and harmonized Q direction, bowling resilience runs prevented notation, and 2022-2026 population span."),
        ("EXECUTIVE_PRESENTATION.md", "Executive Presentation Source", "Verified and harmonized Q direction, bowling resilience runs prevented notation, and 2022-2026 population span."),
        ("CRPI_v3_8_Master_Methodology_Report.html", "Interactive Publication HTML", "Re-rendered publication HTML incorporating latest methodology report text."),
        ("phase_6_2_2_1/PHASE_6_2_2_1_FINAL_CLARIFICATION_REPORT.md", "Master Clarification Report", "Authoritative Phase 6.2.2.1 clarification report addressing all three reviewer exceptions."),
        ("phase_6_2_2_1/wade_pressure_threshold_reconciliation.csv", "Phase 6.2.2.1 Audit Deliverable", "Complete delivery-by-delivery classification of all 402 balls Matthew Wade faced in primary population."),
        ("phase_6_2_2_1/bootstrap_dynamic_player_identity_reconciliation.csv", "Phase 6.2.2.1 Audit Deliverable", "Exhaustive player identity accounting for all 271,065 evaluations across 1,000 bootstrap iterations."),
        ("phase_6_2_2_1/numerical_tolerance_audit.csv", "Phase 6.2.2.1 Audit Deliverable", "Precision and tolerance audit across all 270 players confirming atol=1e-12 compliance."),
        ("phase_6_2_2_1/phase_6_2_2_1_test_results.txt", "Phase 6.2.2.1 Test Verification", "Complete pytest execution log proving 118/118 passing tests across 10 active suites."),
    ]

    records = []
    for rel_p, cat, desc in files_to_track:
        fp = final_sub_dir / rel_p
        if fp.exists():
            sz = fp.stat().st_size
            sha = compute_sha256(fp)
            status = "VERIFIED_PRESENT"
        else:
            sz = 0
            sha = "MISSING"
            status = "MISSING"

        records.append({
            'relative_path': f"outputs/final_submission/{rel_p}".replace('\\', '/'),
            'category': cat,
            'file_size_bytes': sz,
            'sha256_checksum': sha,
            'verification_status': status,
            'change_description': desc
        })

    df = pd.DataFrame(records)
    out_file = OUTPUT_DIR / 'phase_6_2_2_1_publication_change_manifest.csv'
    df.to_csv(out_file, index=False)
    print(f"Exported {len(df)} records to {out_file}")

    print("\n" + "="*80)
    print("PHASE 6.2.2.1 PUBLICATION CHANGE MANIFEST SUMMARY")
    print("="*80)
    print(df[['relative_path', 'file_size_bytes', 'sha256_checksum', 'verification_status']].to_string(index=False))

if __name__ == '__main__':
    main()
