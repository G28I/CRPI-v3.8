"""
crpi_v38/tests/test_crpi_pipeline.py
Unit tests and mathematical integrity verification for CRPI v3.8 pipeline.
"""

import sys
import pytest
import pandas as pd
import numpy as np
import os
from pathlib import Path

# Paths
TEST_DIR = Path(__file__).resolve().parent
PROJECT_DIR = TEST_DIR.parent
DATA_DIR = PROJECT_DIR / "data" / "processed"
OUTPUTS_DIR = PROJECT_DIR / "outputs"

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


def test_config_weights_and_constants():
    """Verify weights and constants definition."""
    from src.config import DEFAULT_WEIGHTS, TIER_MULTIPLIERS, PLAYER_SHRINKAGE_KP
    
    total_w = sum(DEFAULT_WEIGHTS.values())
    assert np.isclose(total_w, 1.0), f"CRPI weights must sum to 1.0, got {total_w}"
    assert DEFAULT_WEIGHTS['impact'] == 0.60
    assert DEFAULT_WEIGHTS['resilience'] == 0.20
    assert DEFAULT_WEIGHTS['repeatability_mad'] == 0.20
    assert PLAYER_SHRINKAGE_KP == 5.0
    assert TIER_MULTIPLIERS['IPL'] == 1.00


def test_exclusion_ledger():
    """Verify exclusion ledger was created and contains valid entries."""
    ledger_path = OUTPUTS_DIR / "exclusion_ledger.csv"
    assert ledger_path.exists(), "Exclusion ledger CSV must exist"
    
    df_ledger = pd.read_csv(ledger_path)
    assert len(df_ledger) >= 30, f"Expected at least 30 excluded matches, got {len(df_ledger)}"
    assert 'match_id' in df_ledger.columns
    assert 'reason' in df_ledger.columns


def test_master_state_integrity():
    """Verify master delivery state has valid legal deliveries and non-null states."""
    state_path = DATA_DIR / "master_state.parquet"
    assert state_path.exists(), "Master state parquet must exist"
    
    df = pd.read_parquet(state_path)
    assert len(df) > 180000, f"Expected >180,000 deliveries, got {len(df)}"
    assert 'is_legal' in df.columns
    assert 'pre_runs' in df.columns
    assert 'pre_wickets' in df.columns
    assert 'balls_remaining' in df.columns
    
    # Check bounds
    assert (df['pre_runs'] >= 0).all()
    assert (df['pre_wickets'] >= 0).all()
    assert (df['pre_wickets'] <= 10).all()
    assert (df['balls_remaining'] >= 0).all()
    assert (df['balls_remaining'] <= 120).all()


def test_pressure_and_baseline_lookups():
    """Verify pressure percentiles and hierarchical expected lookups."""
    p_path = DATA_DIR / "pressure_baseline.parquet"
    assert p_path.exists(), "Pressure baseline parquet must exist"
    
    df = pd.read_parquet(p_path)
    assert 'pressure_percentile' in df.columns
    assert 'is_high_pressure' in df.columns
    assert 'expected_runs' in df.columns
    assert 'expected_bowler_wkt' in df.columns
    
    # Check percentile bounds
    valid_pcts = df['pressure_percentile'].dropna()
    assert (valid_pcts >= 0.0).all()
    assert (valid_pcts <= 100.0).all()
    
    # Check expected runs sanity (between 0.5 and 3.0 runs per ball)
    valid_exp_runs = df['expected_runs'].dropna()
    assert (valid_exp_runs >= 0.5).all()
    assert (valid_exp_runs <= 3.0).all()


def test_crpi_rankings_and_qualifications():
    """Verify batter and bowler rankings, qualification rules, and no NaN scores."""
    bat_path = OUTPUTS_DIR / "batter_rankings.csv"
    bowl_path = OUTPUTS_DIR / "bowler_rankings.csv"
    assert bat_path.exists()
    assert bowl_path.exists()
    
    batters = pd.read_csv(bat_path)
    bowlers = pd.read_csv(bowl_path)
    
    top10_bat = batters[batters['is_qualified']].head(10)
    top10_bowl = bowlers[bowlers['is_qualified']].head(10)
    
    assert len(top10_bat) == 10
    assert len(top10_bowl) == 10
    
    # Check qualification criteria
    assert (top10_bat['hp_balls'] >= 120).all()
    assert (top10_bat['hp_matches'] >= 10).all()
    assert (top10_bowl['hp_balls'] >= 120).all()
    assert (top10_bowl['hp_matches'] >= 10).all()
    
    # Check scores are non-null and realistic
    assert top10_bat['crpi_score'].notna().all()
    assert top10_bowl['crpi_score'].notna().all()
    assert (top10_bat['crpi_score'] >= 50.0).all()
    assert (top10_bowl['crpi_score'] >= 50.0).all()
    
    # Verify descending sort order
    assert list(top10_bat['crpi_score']) == sorted(list(top10_bat['crpi_score']), reverse=True)
    assert list(top10_bowl['crpi_score']) == sorted(list(top10_bowl['crpi_score']), reverse=True)
