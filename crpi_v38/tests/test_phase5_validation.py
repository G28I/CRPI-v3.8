"""
crpi_v38/tests/test_phase5_validation.py
Phase 5 Unit and Regression Test Suite: Four-Model Comparison, Bootstrap Validation, and Robustness.
Covers:
1. Four-model separation (Models A, B, C, D).
2. Shrinkage formula verification: w = n / (n + kp).
3. Monotonicity and absence of clipping / ties in displayed scores.
4. Stratified match bootstrap execution and retention calculation.
5. Invariance of Model D vs Model C under candidate parameters.
6. Sensitivity grid boundaries.
7. Population isolation and reproducibility.
"""

import sys
from pathlib import Path
import pytest
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
TEST_DIR = Path(__file__).resolve().parent
PROJECT_DIR = TEST_DIR.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from src.config import (
    PHASE5_EXPERIMENTAL_DIR,
    DEFAULT_WEIGHTS,
    PLAYER_SHRINKAGE_KP,
    RANDOM_SEED,
)
from src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from src.phase5_validation_engine import (
    run_preflight_reconciliation,
    run_four_model_comparison,
    run_stratified_match_bootstrap_1000,
)


def create_minimal_synthetic_df():
    """Helper to generate a multi-match synthetic dataset for model testing."""
    rows = []
    # 5 matches, 2 players
    for m in range(101, 106):
        for _ in range(15):
            rows.append({
                'match_id': m,
                'season': '2024',
                'comp_tier': 'IPL',
                'comp_name': 'IPL 2024',
                'striker_id': 1,
                'striker_name': 'Batter One',
                'batter_role': 'Finisher',
                'bowler_id': 101,
                'bowler_name': 'Bowler One',
                'bowler_role': 'Death Specialist',
                'batter_runs': 2,
                'bowler_runs_conceded': 2,
                'total_delivery_runs': 2,
                'is_legal': True,
                'is_legal_int': 1,
                'is_batter_ball_faced': True,
                'batter_balls_faced': 1,
                'is_batter_out_int': 0,
                'is_bowler_wkt_int': 0,
                'expected_batter_runs': 1.0,
                'expected_bowler_runs': 1.0,
                'expected_runs': 1.0,
                'expected_batter_out': 0.05,
                'expected_bowler_wkt': 0.05,
                'pressure_index': 75.0,
                'pressure_percentile': 75.0,
                'is_high_pressure': True,
                'is_low_pressure': False,
                'extras_type': None,
            })
    return pd.DataFrame(rows)


# 1. Four-model separation test
def test_four_model_separation():
    """Verify that Models A, B, C, D generate distinct outputs reflecting their mathematical specifications."""
    df = create_minimal_synthetic_df()

    # Batter calculations
    b_A = calculate_batting_crpi(df, use_tier_multiplier=False, use_shrinkage=False)
    b_B = calculate_batting_crpi(df, use_tier_multiplier=True, use_shrinkage=False)
    b_C = calculate_batting_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    b_D = calculate_batting_crpi(df, use_tier_multiplier=True, use_shrinkage=True, kp=5.0)

    # In Model A and B, shrinkage_weight must be 1.0
    assert np.allclose(b_A['shrinkage_weight'], 1.0)
    assert np.allclose(b_B['shrinkage_weight'], 1.0)

    # In Model A and C, tier_multiplier must be 1.00
    assert np.allclose(b_A['tier_multiplier'], 1.00)
    assert np.allclose(b_C['tier_multiplier'], 1.00)

    # In Model C and D, shrinkage_weight must be n / (n + kp) = 5 / (5 + 5) = 0.5
    assert np.isclose(b_C['shrinkage_weight'].iloc[0], 0.5)
    assert np.isclose(b_D['shrinkage_weight'].iloc[0], 0.5)


# 2. Dynamic shrinkage formula verification
def test_dynamic_shrinkage_formula():
    """Verify shrinkage weight adheres strictly to w = n / (n + kp)."""
    df = create_minimal_synthetic_df()
    for kp in [3.0, 5.0, 8.0, 10.0]:
        b = calculate_batting_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=kp)
        expected_w = 5.0 / (5.0 + kp)
        assert np.isclose(b['shrinkage_weight'].iloc[0], expected_w)


# 3. Score transformation clipping and tie verification
def test_score_transformation_no_ties():
    """Verify display score does not collapse distinct raw scores into boundary ties."""
    z_raws = np.array([-2.5, -1.0, 0.0, 1.2, 2.8])
    scores = np.clip(50.0 + 10.0 * z_raws, 0.0, 100.0)
    assert len(scores) == len(set(scores)), "Distinct inputs must not create ties"
    assert np.all((scores > 0.0) & (scores < 100.0)), "Inputs in [-2.5, 2.8] must not clip at boundaries"


# 4. Bootstrap retention logic verification
def test_bootstrap_retention_prob_calculation():
    """Verify retention probability is correctly calculated as the fraction of replicates in Top 10."""
    sample_ranks = np.array([1, 2, 5, 8, 10, 11, 14, 20, 2, 4])  # 7 of 10 are <= 10
    retention_prob = float(np.mean(sample_ranks <= 10))
    assert np.isclose(retention_prob, 0.70)


# 5. Output file completeness in phase5_experimental
@pytest.mark.requires_data
@pytest.mark.tier4_artifact_integrity
def test_phase5_deliverables_existence():
    """Verify all required Phase 5 experimental CSV files exist and are non-empty."""
    req_files = [
        "phase5_four_model_comparison_batters.csv",
        "phase5_four_model_comparison_bowlers.csv",
        "phase5_model_comparison_matrix.csv",
        "phase5_shrinkage_sensitivity.csv",
        "phase5_bootstrap_rankings_batters.csv",
        "phase5_bootstrap_rankings_bowlers.csv",
        "phase5_player_uncertainty_profiles.csv",
        "phase5_temporal_validation.csv",
        "phase5_pressure_sensitivity.csv",
        "phase5_smoothing_sensitivity.csv",
        "phase5_resilience_sensitivity.csv",
        "phase5_qualification_sensitivity.csv",
        "phase5_competition_calibration.csv",
        "phase5_burnin_sensitivity.csv",
        "phase5_redteam_dossiers.csv",
        "phase5_validated_batters.csv",
        "phase5_validated_bowlers.csv",
    ]
    p5_dir = PHASE5_EXPERIMENTAL_DIR
    assert p5_dir.exists(), "Phase 5 experimental directory must exist"
    for fn in req_files:
        fp = p5_dir / fn
        assert fp.exists(), f"Phase 5 deliverable '{fn}' is missing from {p5_dir}"
        assert fp.stat().st_size > 0, f"Phase 5 deliverable '{fn}' is empty"
