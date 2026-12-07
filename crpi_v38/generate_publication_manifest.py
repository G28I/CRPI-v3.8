"""
generate_publication_manifest.py
CRPI v3.8 — Phase 6.2.2: Final Publication Manifest.

Catalogs, validates, and computes SHA-256 checksums for all official submission deliverables,
authoritative publication formats, dossiers, and audit artifacts.

Generates:
    crpi_v38/outputs/final_submission/phase_6_2_2/final_publication_manifest.csv
"""

import sys
import os
import hashlib
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
OUTPUT_DIR = BASE_DIR / "outputs" / "final_submission" / "phase_6_2_2"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def compute_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def run_manifest():
    final_sub_dir = BASE_DIR / "outputs" / "final_submission"

    artifacts_meta = [
        # Executive Deliverables
        ("CRPI_v3_8_Master_Methodology_Report.pdf", "Executive Deliverable", "Authoritative PDF Publication", "PDF", "Official master technical methodology report formatted with LaTeX/MathML math and styling."),
        ("CRPI_v3_8_Master_Methodology_Report.html", "Executive Deliverable", "Authoritative HTML Publication", "HTML", "Interactive master technical methodology report with rendered MathML and mobile-responsive styling."),
        ("CRPI_v3_8_Executive_Presentation.pptx", "Executive Deliverable", "Authoritative Presentation Deck", "PPTX", "Executive PowerPoint presentation deck for Rajasthan Royals leadership review."),
        ("CRPI_V3_8_MASTER_FINAL_REPORT.md", "Executive Deliverable", "Authoritative Source Markdown", "MD", "Full master methodology report source in GitHub-flavored Markdown."),
        ("EXECUTIVE_PRESENTATION.md", "Executive Deliverable", "Authoritative Presentation Source", "MD", "Executive presentation source in GitHub-flavored Markdown."),

        # Rankings
        ("rankings/final_model_c_batters_full.csv", "Model C Rankings", "Authoritative Primary Batting Rankings", "CSV", "Official locked Model C batting rankings for all 129 qualified batters (kp=5.0, m_tier=1.00)."),
        ("rankings/final_model_c_bowlers_full.csv", "Model C Rankings", "Authoritative Primary Bowling Rankings", "CSV", "Official locked Model C bowling rankings for all 141 qualified bowlers (kp=5.0, m_tier=1.00)."),
        ("rankings/phase6_1_model_c_bootstrap_batters.csv", "Bootstrap Uncertainty", "Authoritative Batting Bootstrap Summary", "CSV", "1,000-iteration stratified match-level bootstrap summary for 129 qualified batters."),
        ("rankings/phase6_1_model_c_bootstrap_bowlers.csv", "Bootstrap Uncertainty", "Authoritative Bowling Bootstrap Summary", "CSV", "1,000-iteration stratified match-level bootstrap summary for 141 qualified bowlers."),

        # Supplementary & Provenance
        ("phase_6_2/model_c_bootstrap_comparison.csv", "Bootstrap Provenance", "Audit Evidence", "CSV", "Comparative rank invariance verification between Phase 5 and Phase 6.1 bootstrap runs."),
        ("phase_6_2/model_c_bootstrap_provenance_manifest.json", "Bootstrap Provenance", "Audit Evidence", "JSON", "Execution environment, random seed, script hash, and input data hashes for bootstrap rerun."),

        # Player Dossiers
        ("player_dossiers/BAT_01_Matthew_Wade.md", "Player Dossier", "Authoritative Batting Dossier #1", "MD", "Candidate evidence dossier for Matthew Wade (Rank #1 Batter)."),
        ("player_dossiers/BAT_02_Tim_David.md", "Player Dossier", "Authoritative Batting Dossier #2", "MD", "Candidate evidence dossier for Tim David (Rank #2 Batter)."),
        ("player_dossiers/BAT_03_Naman_Dhir.md", "Player Dossier", "Authoritative Batting Dossier #3", "MD", "Candidate evidence dossier for Naman Dhir (Rank #3 Batter)."),
        ("player_dossiers/BAT_04_Namboori_Tilak_Varma.md", "Player Dossier", "Authoritative Batting Dossier #4", "MD", "Candidate evidence dossier for Namboori Tilak Varma (Rank #4 Batter)."),
        ("player_dossiers/BAT_05_Tristan_Stubbs.md", "Player Dossier", "Authoritative Batting Dossier #5", "MD", "Candidate evidence dossier for Tristan Stubbs (Rank #5 Batter)."),
        ("player_dossiers/BAT_06_Shashank_Singh.md", "Player Dossier", "Authoritative Batting Dossier #6", "MD", "Candidate evidence dossier for Shashank Singh (Rank #6 Batter)."),
        ("player_dossiers/BAT_07_Suryakumar_Yadav.md", "Player Dossier", "Authoritative Batting Dossier #7", "MD", "Candidate evidence dossier for Suryakumar Yadav (Rank #7 Batter)."),
        ("player_dossiers/BAT_08_Ashutosh_Sharma.md", "Player Dossier", "Authoritative Batting Dossier #8", "MD", "Candidate evidence dossier for Ashutosh Sharma (Rank #8 Batter)."),
        ("player_dossiers/BAT_09_Andre_Russell.md", "Player Dossier", "Authoritative Batting Dossier #9", "MD", "Candidate evidence dossier for Andre Russell (Rank #9 Batter)."),
        ("player_dossiers/BAT_10_David_Miller.md", "Player Dossier", "Authoritative Batting Dossier #10", "MD", "Candidate evidence dossier for David Miller (Rank #10 Batter)."),

        ("player_dossiers/BOWL_01_Sai_Kishore.md", "Player Dossier", "Authoritative Bowling Dossier #1", "MD", "Candidate evidence dossier for Sai Kishore (Rank #1 Bowler)."),
        ("player_dossiers/BOWL_02_Akeal_Hosein.md", "Player Dossier", "Authoritative Bowling Dossier #2", "MD", "Candidate evidence dossier for Akeal Hosein (Rank #2 Bowler)."),
        ("player_dossiers/BOWL_03_Abrar_Ahmed.md", "Player Dossier", "Authoritative Bowling Dossier #3", "MD", "Candidate evidence dossier for Abrar Ahmed (Rank #3 Bowler)."),
        ("player_dossiers/BOWL_04_Sunil_Narine.md", "Player Dossier", "Authoritative Bowling Dossier #4", "MD", "Candidate evidence dossier for Sunil Narine (Rank #4 Bowler)."),
        ("player_dossiers/BOWL_05_Mohammad_Nawaz.md", "Player Dossier", "Authoritative Bowling Dossier #5", "MD", "Candidate evidence dossier for Mohammad Nawaz (Rank #5 Bowler)."),
        ("player_dossiers/BOWL_06_Sufiyan_Muqeem.md", "Player Dossier", "Authoritative Bowling Dossier #6", "MD", "Candidate evidence dossier for Sufiyan Muqeem (Rank #6 Bowler)."),
        ("player_dossiers/BOWL_07_Mahedi_Hasan.md", "Player Dossier", "Authoritative Bowling Dossier #7", "MD", "Candidate evidence dossier for Mahedi Hasan (Rank #7 Bowler)."),
        ("player_dossiers/BOWL_08_Kagiso_Rabada.md", "Player Dossier", "Authoritative Bowling Dossier #8", "MD", "Candidate evidence dossier for Kagiso Rabada (Rank #8 Bowler)."),
        ("player_dossiers/BOWL_09_Jamie_Overton.md", "Player Dossier", "Authoritative Bowling Dossier #9", "MD", "Candidate evidence dossier for Jamie Overton (Rank #9 Bowler)."),
        ("player_dossiers/BOWL_10_Mohit_Sharma.md", "Player Dossier", "Authoritative Bowling Dossier #10", "MD", "Candidate evidence dossier for Mohit Sharma (Rank #10 Bowler)."),

        ("player_dossiers/BOWL_ALT_01_Kyle_Jamieson.md", "Supplementary Dossier", "Supplementary Alternative Bowling Dossier", "MD", "Special tactical contingency dossier for Kyle Jamieson (Phase-Conditioned Sensitivity Rank #5)."),
        ("player_dossiers/README.md", "Player Dossier Index", "Authoritative Index", "MD", "Master index of all 21 player dossiers and taxonomy criteria."),

        # Phase 6.2.2 Outputs
        ("phase_6_2_2/score_transformation_final_reconciliation.csv", "Phase 6.2.2 Audit", "Authoritative Audit Evidence", "CSV", "Delivery-weighted tier multiplier transformation proof across all 270 players (129 batters, 141 bowlers)."),
        ("phase_6_2_2/bootstrap_replicate_population_reconciliation.csv", "Phase 6.2.2 Audit", "Authoritative Audit Evidence", "CSV", "Reconciles 271,065 dynamic player evaluations across 1,000 bootstrap iterations."),
        ("phase_6_2_2/wade_match_level_reconciliation.csv", "Phase 6.2.2 Audit", "Authoritative Audit Evidence", "CSV", "Complete 28-match record for Matthew Wade (16 HP matches, 208 HP balls, 11 IPL matches with 0 HP balls)."),
        ("phase_6_2_2/bowling_resilience_sign_convention_audit.csv", "Phase 6.2.2 Audit", "Authoritative Audit Evidence", "CSV", "Audit of delta_econ and resilience sign convention across all 141 qualified bowlers."),
        ("phase_6_2_2/test_module_inventory.csv", "Phase 6.2.2 Audit", "Authoritative Audit Evidence", "CSV", "Inventory of all 11 test files in crpi_v38/tests/, proving 109 passing tests across 9 suites."),
        ("phase_6_2_2/primary_population_season_reconciliation.csv", "Phase 6.2.2 Audit", "Authoritative Audit Evidence", "CSV", "Season-by-season match, delivery, and exclusion reconciliation for the 826-match population (2022-2026)."),
        ("phase_6_2_2/PHASE_6_2_2_EXCEPTION_CLOSURE_REPORT.md", "Phase 6.2.2 Audit", "Authoritative Master Report", "MD", "Master Exception Closure Report issuing final PASS verdict for official release."),
    ]

    records = []
    missing_count = 0
    for rel_path, category, role, fmt, desc in artifacts_meta:
        full_path = final_sub_dir / rel_path
        if full_path.exists():
            sz = os.path.getsize(full_path)
            sha = compute_sha256(full_path)
            status = "VERIFIED_PRESENT"
        else:
            sz = 0
            sha = "MISSING"
            status = "MISSING"
            missing_count += 1

        records.append({
            'relative_path': f"outputs/final_submission/{rel_path}".replace('\\', '/'),
            'category': category,
            'publication_role': role,
            'file_format': fmt,
            'size_bytes': sz,
            'sha256_checksum': sha,
            'status': status,
            'description': desc
        })

    manifest_df = pd.DataFrame(records)
    out_file = OUTPUT_DIR / 'final_publication_manifest.csv'
    manifest_df.to_csv(out_file, index=False)
    print(f"Exported {len(manifest_df)} cataloged deliverables to {out_file}")

    print("\n" + "="*80)
    print("FINAL PUBLICATION MANIFEST SUMMARY")
    print("="*80)
    print(f"Total Artifacts Cataloged: {len(manifest_df)}")
    print(f"Verified Present: {(manifest_df['status'] == 'VERIFIED_PRESENT').sum()}")
    print(f"Missing Artifacts: {missing_count}")
    print("\nBreakdown by Category:")
    print(manifest_df.groupby('category')['status'].count().to_string())

if __name__ == '__main__':
    run_manifest()
