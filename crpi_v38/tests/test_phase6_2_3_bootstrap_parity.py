"""
test_phase6_2_3_bootstrap_parity.py
CRPI v3.8 Phase 6.2.3 — Automated Verification & Regression Tests for Bootstrap Scoring Integrity.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)
"""

import sys
from pathlib import Path
import pytest
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from src.config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
    WICKET_VALUATION_RUNS,
    DEFAULT_WEIGHTS,
)

PHASE_DIR = OUTPUTS_DIR / "final_submission" / "phase_6_2_3"
RANKINGS_DIR = OUTPUTS_DIR / "final_submission" / "rankings"


@pytest.fixture(scope="module")
def primary_df():
    input_path = PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet"
    if not input_path.exists():
        input_path = PROCESSED_DATA_DIR / "pressure_baseline.parquet"
    return pd.read_parquet(input_path)


@pytest.fixture(scope="module")
def locked_batters():
    return pd.read_csv(RANKINGS_DIR / "final_model_c_batters_full.csv")


@pytest.fixture(scope="module")
def locked_bowlers():
    return pd.read_csv(RANKINGS_DIR / "final_model_c_bowlers_full.csv")


def test_test1_no_resampling_identity_batting(primary_df, locked_batters):
    """Test 1: Verify exact agreement between authoritative scorer and locked batting outputs (atol <= 1e-12)."""
    scored = calculate_batting_crpi(primary_df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    qual = scored[scored['is_qualified']].sort_values('qualified_rank').reset_index(drop=True)

    assert len(qual) == 129, f"Expected 129 qualified batters, found {len(qual)}"
    merged = pd.merge(qual, locked_batters, on='player_id', suffixes=('_calc', '_locked'))
    assert len(merged) == 129

    max_score_diff = np.max(np.abs(merged['crpi_score_calc'] - merged['crpi_score_locked']))
    max_crpi_diff = np.max(np.abs(merged['crpi_final_calc'] - merged['crpi_final_locked']))
    max_raw_diff = np.max(np.abs(merged['crpi_raw_calc'] - merged['crpi_raw_locked']))

    assert max_score_diff <= 1e-12, f"Batting score diff {max_score_diff} exceeds 1e-12"
    assert max_crpi_diff <= 1e-12, f"Batting crpi diff {max_crpi_diff} exceeds 1e-12"
    assert max_raw_diff <= 1e-12, f"Batting raw diff {max_raw_diff} exceeds 1e-12"


def test_test1_no_resampling_identity_bowling(primary_df, locked_bowlers):
    """Test 1: Verify exact agreement between authoritative scorer and locked bowling outputs (atol <= 1e-12)."""
    scored = calculate_bowling_crpi(primary_df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    qual = scored[scored['is_qualified']].sort_values('qualified_rank').reset_index(drop=True)

    assert len(qual) == 141, f"Expected 141 qualified bowlers, found {len(qual)}"
    merged = pd.merge(qual, locked_bowlers, on='player_id', suffixes=('_calc', '_locked'))
    assert len(merged) == 141

    max_score_diff = np.max(np.abs(merged['crpi_score_calc'] - merged['crpi_score_locked']))
    max_crpi_diff = np.max(np.abs(merged['crpi_final_calc'] - merged['crpi_final_locked']))
    max_raw_diff = np.max(np.abs(merged['crpi_raw_calc'] - merged['crpi_raw_locked']))

    assert max_score_diff <= 1e-12, f"Bowling score diff {max_score_diff} exceeds 1e-12"
    assert max_crpi_diff <= 1e-12, f"Bowling crpi diff {max_crpi_diff} exceeds 1e-12"
    assert max_raw_diff <= 1e-12, f"Bowling raw diff {max_raw_diff} exceeds 1e-12"


def test_test5_primary_top10_integrity(locked_batters, locked_bowlers):
    """Test 5: Verify official Top 10 batting and bowling lists are strictly preserved."""
    top10_bat_names = locked_batters.head(10)['player_name'].tolist()
    top10_bowl_names = locked_bowlers.head(10)['player_name'].tolist()

    expected_bat_names = [
        "Matthew Wade", "Tim David", "Naman Dhir", "Namboori Tilak Varma",
        "Tristan Stubbs", "Shashank Singh", "Suryakumar Yadav", "Ashutosh Sharma",
        "Andre Russell", "David Miller"
    ]
    expected_bowl_names = [
        "Sai Kishore", "Akeal Hosein", "Abrar Ahmed", "Sunil Narine",
        "Mohammad Nawaz", "Sufiyan Muqeem", "Mahedi Hasan", "Kagiso Rabada",
        "Jamie Overton", "Mohit Sharma"
    ]

    assert top10_bat_names == expected_bat_names, f"Top 10 Batters mismatch: {top10_bat_names}"
    assert top10_bowl_names == expected_bowl_names, f"Top 10 Bowlers mismatch: {top10_bowl_names}"


def test_test1_identity_deliverable_artifact():
    """Verify bootstrap_primary_scorer_identity_test.csv exists and contains 270 passed rows."""
    p = PHASE_DIR / "bootstrap_primary_scorer_identity_test.csv"
    assert p.exists(), f"Missing deliverable: {p}"
    df = pd.read_csv(p)
    assert len(df) == 270
    assert df['passed_tolerance'].all()
    assert (df['diff_crpi_score'] <= 1e-12).all()


def test_test2_replicate_parity_deliverable_artifact():
    """Verify bootstrap_replicate_scoring_parity.csv exists and contains 100% passed rows."""
    p = PHASE_DIR / "bootstrap_replicate_scoring_parity.csv"
    assert p.exists(), f"Missing deliverable: {p}"
    df = pd.read_csv(p)
    assert len(df) > 1000
    assert df['passed_parity'].all()
    assert (df['abs_score_diff'] <= 1e-12).all()


def test_test3_population_reconciliation_deliverable_artifact():
    """Verify bootstrap_population_reconciliation.csv exists and has 5 cohort categories."""
    p = PHASE_DIR / "bootstrap_population_reconciliation.csv"
    assert p.exists(), f"Missing deliverable: {p}"
    df = pd.read_csv(p)
    assert len(df) == 5
    # Category 1 must have 129 batters, 141 bowlers, 270 records, 214 distinct, 56 shared
    c1 = df.iloc[0]
    assert c1['batting_count'] == 129
    assert c1['bowling_count'] == 141
    assert c1['combined_candidate_records'] == 270
    assert c1['distinct_player_identities'] == 214
    assert c1['shared_identities'] == 56


def test_test4_uncertainty_tables_deliverables_artifacts():
    """Verify corrected_model_c_bootstrap_batters.csv and bowlers.csv exist and have exact row counts."""
    p_bat = PHASE_DIR / "corrected_model_c_bootstrap_batters.csv"
    p_bowl = PHASE_DIR / "corrected_model_c_bootstrap_bowlers.csv"
    p_rel = PHASE_DIR / "corrected_model_c_reliability_summary.csv"
    assert p_bat.exists(), f"Missing deliverable: {p_bat}"
    assert p_bowl.exists(), f"Missing deliverable: {p_bowl}"
    assert p_rel.exists(), f"Missing deliverable: {p_rel}"

    df_bat = pd.read_csv(p_bat)
    df_bowl = pd.read_csv(p_bowl)
    df_rel = pd.read_csv(p_rel)

    assert len(df_bat) == 129
    assert len(df_bowl) == 141
    assert len(df_rel) == 30


def test_test5_primary_ranking_integrity_artifact():
    """Verify primary_ranking_integrity_comparison.csv exists and all 270 players pass."""
    p = PHASE_DIR / "primary_ranking_integrity_comparison.csv"
    assert p.exists(), f"Missing deliverable: {p}"
    df = pd.read_csv(p)
    assert len(df) == 270
    assert (df['integrity_status'] == 'PASS').all()
    assert (df['abs_score_diff'] <= 1e-12).all()
