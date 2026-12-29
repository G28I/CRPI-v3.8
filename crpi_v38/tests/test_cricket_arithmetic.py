"""
crpi_v38/tests/test_cricket_arithmetic.py
Automated tests for exact cricket overs arithmetic, legal-ball parsing,
and fractional over validation (Phase 2.2.1 Section 3).
"""

import os
import pandas as pd
import numpy as np
import pytest
from crpi_v38.src.etl_utils import parse_cricket_overs_to_balls
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

pytestmark = [pytest.mark.synthetic_ci, pytest.mark.tier1_unit]


def test_fractional_cricket_overs():
    """Verify exact cricket notation base-6 arithmetic: O.B = (O * 6) + B."""
    # 5.2 overs means 5 completed overs (30 balls) + 2 balls = 32 balls
    assert parse_cricket_overs_to_balls(5.2) == 32
    assert parse_cricket_overs_to_balls("5.2") == 32
    
    # 15.3 overs means 15 completed overs (90 balls) + 3 balls = 93 balls
    assert parse_cricket_overs_to_balls(15.3) == 93
    assert parse_cricket_overs_to_balls("15.3") == 93
    
    # Boundary: 0.1 overs = 1 ball; 0.5 overs = 5 balls
    assert parse_cricket_overs_to_balls(0.1) == 1
    assert parse_cricket_overs_to_balls(0.5) == 5


def test_standard_completed_overs():
    """Verify standard completed overs (18 overs, 19 overs, 20 overs)."""
    assert parse_cricket_overs_to_balls(18) == 108
    assert parse_cricket_overs_to_balls(18.0) == 108
    assert parse_cricket_overs_to_balls("18") == 108
    
    assert parse_cricket_overs_to_balls(19) == 114
    assert parse_cricket_overs_to_balls(19.0) == 114
    assert parse_cricket_overs_to_balls("19") == 114
    
    assert parse_cricket_overs_to_balls(20) == 120
    assert parse_cricket_overs_to_balls(20.0) == 120


def test_revised_innings_allocations_in_balls():
    """Verify matches.csv revised overs stored directly in total legal balls (> 20)."""
    assert parse_cricket_overs_to_balls(90.0) == 90    # 15 overs * 6 = 90 balls
    assert parse_cricket_overs_to_balls(108.0) == 108  # 18 overs * 6 = 108 balls
    assert parse_cricket_overs_to_balls(114.0) == 114  # 19 overs * 6 = 114 balls
    assert parse_cricket_overs_to_balls(72.0) == 72    # 12 overs * 6 = 72 balls
    assert parse_cricket_overs_to_balls(54.0) == 54    # 9 overs * 6 = 54 balls


def test_invalid_cricket_notation():
    """Verify that remaining balls component B >= 6 raises ValueError."""
    with pytest.raises(ValueError):
        parse_cricket_overs_to_balls(5.6)
        
    with pytest.raises(ValueError):
        parse_cricket_overs_to_balls("12.8")
        
    with pytest.raises(ValueError):
        parse_cricket_overs_to_balls("3.7")


def test_tier1_zero_variance_and_wickets_crpi(tmp_path, monkeypatch):
    """Tier 1: Verify zero-std role standardization produces exact 50.0 score without NaN/Inf."""
    rows = []
    # Two batters with identical runs/balls across matches -> zero variance role population
    for mid in range(1, 5):
        for b_id, name in [(101, "Alpha"), (102, "Beta")]:
            rows.append({
                "match_id": mid,
                "innings": 1,
                "overid": 18,
                "season": "2024",
                "year": 2024,
                "comp_tier": "IPL",
                "striker_id": b_id,
                "striker_name": name,
                "bowler_id": 201,
                "bowler_name": "Bowler1",
                "batter_role": "Finisher",
                "bowler_role": "Death Specialist",
                "batting_order": 5,
                "batter_runs": 2,
                "batter_balls_faced": 1,
                "is_batter_ball_faced": True,
                "is_batter_out": False,
                "is_batter_out_int": 0,
                "is_legal": True,
                "is_legal_int": 1,
                "extras_type": "none",
                "bowler_runs_conceded": 2,
                "bowler_chargeable_runs": 2,
                "is_bowler_wicket": False,
                "is_bowler_wkt_int": 0,
                "is_high_pressure": True,
                "pressure_percentile": 85.0,
                "expected_batter_runs": 1.5,
                "expected_batter_out": 0.05,
                "expected_bowler_runs": 1.5,
                "expected_bowler_wkt": 0.05,
                "phase": "death",
            })
    df = pd.DataFrame(rows)
    bat = calculate_batting_crpi(df, min_balls_qualify=2, min_matches_qualify=2, use_tier_multiplier=False)
    bowl = calculate_bowling_crpi(df, min_balls_qualify=2, min_matches_qualify=2, use_tier_multiplier=False)
    assert np.all(np.isfinite(bat["crpi_score"].values))
    assert np.all(np.isfinite(bowl["crpi_score"].values))
    assert np.allclose(bat["crpi_score"].values, 50.0, atol=1e-12)
    assert np.allclose(bowl["crpi_score"].values, 50.0, atol=1e-12)


def test_tier1_strict_data_dir_isolation(tmp_path, monkeypatch):
    """Tier 1: Verify CRPI_STRICT_DATA_DIR=1 blocks silent fallback to workspace Data/."""
    from crpi_v38.src.config import find_data_file

    empty_dir = tmp_path / "strict_empty"
    empty_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("CRPI_DATA_DIR", str(empty_dir))
    monkeypatch.setenv("CRPI_STRICT_DATA_DIR", "1")
    with pytest.raises(FileNotFoundError):
        find_data_file("matches.csv")
