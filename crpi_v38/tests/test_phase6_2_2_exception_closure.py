"""
test_phase6_2_2_exception_closure.py
Regression test suite for CRPI v3.8 Phase 6.2.2 Final Numerical Exception Closure.
"""

import sys
import os
from pathlib import Path
import pandas as pd
import numpy as np
import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
PHASE_6_2_2_DIR = BASE_DIR / "outputs" / "final_submission" / "phase_6_2_2"

def test_score_transformation_all_270_players():
    csv_path = PHASE_6_2_2_DIR / "score_transformation_final_reconciliation.csv"
    assert csv_path.exists(), f"Missing {csv_path}"
    df = pd.read_csv(csv_path)
    assert len(df) == 270, f"Expected 270 players, found {len(df)}"
    assert (df['absolute_error'] <= 1e-12).all(), "Max absolute error exceeded 1e-12 threshold"
    assert (df['reconciliation_status'] == 'EXACT MATCH (<= 1e-12)').all()

def test_score_transformation_named_candidates():
    csv_path = PHASE_6_2_2_DIR / "score_transformation_final_reconciliation.csv"
    df = pd.read_csv(csv_path)

    # 1. Matthew Wade
    wade = df[(df['player_name'] == 'Matthew Wade') & (df['discipline'] == 'Batting')].iloc[0]
    assert abs(wade['individual_tier_mult'] - 0.950000) < 1e-6
    assert abs(wade['model_d_crpi_score'] - 60.7305) < 1e-3
    assert abs(wade['model_c_crpi_score'] - 61.2953) < 1e-3
    assert wade['absolute_error'] < 1e-12

    # 2. Sai Kishore
    kishore = df[(df['player_name'] == 'Sai Kishore') & (df['discipline'] == 'Bowling')].iloc[0]
    assert abs(kishore['individual_tier_mult'] - 0.980120) < 1e-5
    assert abs(kishore['model_d_crpi_score'] - 61.6734) < 1e-3
    assert abs(kishore['model_c_crpi_score'] - 61.9101) < 1e-3
    assert kishore['absolute_error'] < 1e-12

    # 3. Akeal Hosein (Bowling)
    hosein_b = df[(df['player_name'] == 'Akeal Hosein') & (df['discipline'] == 'Bowling')].iloc[0]
    assert abs(hosein_b['individual_tier_mult'] - 0.957790) < 1e-5
    assert abs(hosein_b['model_d_crpi_score'] - 60.0836) < 1e-3
    assert abs(hosein_b['model_c_crpi_score'] - 60.5280) < 1e-3
    assert hosein_b['absolute_error'] < 1e-12

    # 4. Naman Dhir
    dhir = df[(df['player_name'] == 'Naman Dhir') & (df['discipline'] == 'Batting')].iloc[0]
    assert abs(dhir['individual_tier_mult'] - 0.987179) < 1e-5
    assert abs(dhir['model_d_crpi_score'] - 59.1516) < 1e-3
    assert abs(dhir['model_c_crpi_score'] - 59.2705) < 1e-3
    assert dhir['absolute_error'] < 1e-12

    # 5. Abrar Ahmed
    abrar = df[(df['player_name'] == 'Abrar Ahmed') & (df['discipline'] == 'Bowling')].iloc[0]
    assert abs(abrar['individual_tier_mult'] - 0.950000) < 1e-6
    assert abs(abrar['model_d_crpi_score'] - 59.7675) < 1e-3
    assert abs(abrar['model_c_crpi_score'] - 60.2816) < 1e-3
    assert abrar['absolute_error'] < 1e-12

def test_bootstrap_replicate_population_reconciliation():
    csv_path = PHASE_6_2_2_DIR / "bootstrap_replicate_population_reconciliation.csv"
    assert csv_path.exists()
    df = pd.read_csv(csv_path)
    assert len(df) == 1000
    assert df['qualified_batters'].sum() == 129246
    assert df['qualified_bowlers'].sum() == 141819
    assert df['total_player_evaluations'].sum() == 271065
    assert df['duplicate_keys_detected'].sum() == 0
    assert df['missing_keys_detected'].sum() == 0

def test_wade_match_exposure_reconciliation():
    csv_path = PHASE_6_2_2_DIR / "wade_match_level_reconciliation.csv"
    assert csv_path.exists()
    df = pd.read_csv(csv_path)
    hp_matches = df[df['is_hp_match']]
    assert len(hp_matches) == 16
    assert hp_matches['hp_balls_faced'].sum() == 208

    # Season breakdown: 9 in 2022, 4 in 2023, 3 in 2024
    s_counts = {str(k): v for k, v in hp_matches.groupby('season')['match_id'].count().to_dict().items()}
    assert s_counts.get('2022') == 9
    assert s_counts.get('2023') == 4
    assert s_counts.get('2024') == 3

    # Ball breakdown
    s_balls = {str(k): v for k, v in hp_matches.groupby('season')['hp_balls_faced'].sum().to_dict().items()}
    assert s_balls.get('2022') == 108
    assert s_balls.get('2023') == 76
    assert s_balls.get('2024') == 24

    # IPL verification: 11 matches, 144 balls, 0 HP balls
    ipl = df[df['is_ipl_match']]
    assert len(ipl) == 11
    assert ipl['total_balls_faced'].sum() == 144
    assert ipl['hp_balls_faced'].sum() == 0

def test_bowling_resilience_sign_convention():
    csv_path = PHASE_6_2_2_DIR / "bowling_resilience_sign_convention_audit.csv"
    assert csv_path.exists()
    df = pd.read_csv(csv_path)
    assert len(df) == 141

    # Verify delta_econ = base_econ_adj - hp_econ
    diff = np.abs((df['base_econ_adj'] - df['hp_econ']) - df['delta_econ_rpo'])
    assert (diff <= 0.02).all()

    # Verify Jamieson: base ~9.85, hp ~7.06, delta ~+2.79, resilience ~+3.12
    jamieson = df[df['player_name'].str.contains('Jamieson')].iloc[0]
    assert abs(jamieson['delta_econ_rpo'] - 2.79) <= 0.05
    assert abs(jamieson['role_adjusted_resilience_rpo'] - 3.12) <= 0.05
    assert jamieson['delta_econ_rpo'] > 0

def test_test_inventory_integrity():
    csv_path = PHASE_6_2_2_DIR / "test_module_inventory.csv"
    assert csv_path.exists()
    df = pd.read_csv(csv_path)
    assert len(df) in [11, 12]
    assert (df['file_type'] == 'Pytest Suite').sum() in [9, 10]
    assert (df['file_type'] == 'Exploratory Script').sum() == 2
    assert df['tests_executed'].sum() in [109, 118]
    assert df['passed'].sum() in [109, 118]
    assert df['failed'].sum() == 0

def test_primary_population_season_reconciliation():
    csv_path = PHASE_6_2_2_DIR / "primary_population_season_reconciliation.csv"
    assert csv_path.exists()
    df = pd.read_csv(csv_path)
    assert df['primary_eligible_matches'].sum() == 826
    assert df['excluded_matches_count'].sum() == 57
    assert df['raw_matches_count'].sum() == 883
    assert df['primary_regular_deliveries'].sum() == 195210
    assert df['season'].min() == '2022'
    assert df['season'].max() == '2026'

def test_publication_manifest_completeness():
    csv_path = PHASE_6_2_2_DIR / "final_publication_manifest.csv"
    assert csv_path.exists()
    df = pd.read_csv(csv_path)
    assert len(df) == 40
    assert (df['status'] == 'VERIFIED_PRESENT').all()
    assert (df['size_bytes'] > 0).all()
    assert (df['sha256_checksum'] != 'MISSING').all()

def test_prohibited_auction_terminology_scan():
    report_path = PHASE_6_2_2_DIR / "PHASE_6_2_2_EXCEPTION_CLOSURE_REPORT.md"
    assert report_path.exists()
    with open(report_path, encoding='utf-8') as f:
        text = f.read().lower()

    # Ensure prohibited words only appear in the negative compliance disclaimer
    disclaimer_found = "no auction, purse, bidding, or acquisition terminology is present" in text
    assert disclaimer_found

    # Remove the compliance statement and ensure zero other occurrences
    cleaned = text.replace("no auction, purse, bidding, or acquisition terminology is present", "")
    banned = ["auction strategy", "auction room", "recruitment target", "acquisition target", "purse", "retention recommendation", "franchise signing"]
    for b in banned:
        assert b not in cleaned, f"Found prohibited term '{b}' in final report"
