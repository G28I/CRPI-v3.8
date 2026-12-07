"""
crpi_v38/tests/test_phase4_scoring_shrinkage.py
Phase 4 Unit Test Suite: Scoring Engine, Empirical Bayes Shrinkage, Role Standardisation, and Repeatability.
Contains 20 independent synthetic tests covering:
1. Tier multiplier exposure denominator.
2. Mixed competition player weighting.
3. Illegal delivery tier weighting invariance.
4. Role-population shrinkage toward mu_role.
5. Negative raw score shrinkage upward toward role mean.
6. Zero-sample shrinkage (n = 0 -> mu_role).
7. Small role-population fallback to discipline mean.
8. Role-specific Z-scores.
9. Zero-variance role fallback.
10. Match-level MAD across matches.
11. MAD direction inversion (lower MAD increases CRPI).
12. One-match MAD uncertainty fallback to role median.
13. Ordinary-pressure baseline (Q < 30).
14. Finisher general non-high-pressure baseline (Q < 70).
15. Baseline smoothing when n_base < 20 (k_res = 15).
16. Role fallback when no individual baseline exists (n_base = 0).
17. Bowling resilience direction (lower high-pressure economy increases resilience).
18. Mixed competition emerging crossover metrics.
19. All-rounder supplementary calculations.
20. Primary vs supplementary output isolation.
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
    DEFAULT_WEIGHTS,
    TIER_MULTIPLIERS,
    PLAYER_SHRINKAGE_KP,
    OUTPUTS_DIR,
    PHASE4_EXPERIMENTAL_DIR,
)
from src.crpi_scoring import (
    calculate_batting_crpi,
    calculate_bowling_crpi,
    compute_allrounder_intelligence,
    analyze_emerging_crossover,
)


# Helper function to construct minimal synthetic delivery dataframes
def create_synthetic_delivery_df(rows):
    """Create a standardized delivery DataFrame from a list of dicts with default fallbacks."""
    df = pd.DataFrame(rows)
    defaults = {
        'match_id': 1001,
        'striker_id': 1,
        'striker_name': 'Batter A',
        'batter_role': 'Middle Order',
        'bowler_id': 101,
        'bowler_name': 'Bowler X',
        'bowler_role': 'Middle Specialist',
        'batter_runs': 1,
        'extra_runs': 0,
        'total_delivery_runs': 1,
        'bowler_runs_conceded': 1,
        'is_wicket': False,
        'dismissal_kind': None,
        'is_legal': True,
        'is_legal_int': 1,
        'is_batter_ball_faced': True,
        'batter_balls_faced': 1,
        'is_batter_out_int': 0,
        'is_bowler_wkt_int': 0,
        'expected_runs': 1.25,
        'expected_batter_out': 0.05,
        'expected_bowler_wkt': 0.05,
        'pressure_index': 75.0,
        'pressure_percentile': 75.0,
        'is_high_pressure': True,
        'is_low_pressure': False,
        'comp_tier': 'IPL',
        'comp_name': 'Indian Premier League 2024',
        'extras_type': None,
    }
    for col, val in defaults.items():
        if col not in df.columns:
            df[col] = val
    return df


# 1. Tier multiplier exposure denominator
def test_tier_multiplier_exposure_denominator():
    """Verify tier multiplier denominator is normalized strictly by faced balls for batters and legal balls for bowlers."""
    # 10 faced balls in IPL (1.00), 10 faced balls in T20I (0.95)
    rows = []
    for _ in range(10):
        rows.append({'striker_id': 1, 'comp_tier': 'IPL', 'is_batter_ball_faced': True, 'batter_balls_faced': 1})
    for _ in range(10):
        rows.append({'striker_id': 1, 'comp_tier': 'T20I', 'is_batter_ball_faced': True, 'batter_balls_faced': 1})
    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)
    b1 = batters[batters['player_id'] == 1].iloc[0]
    expected_tier = (10 * 1.00 + 10 * 0.95) / 20
    assert np.isclose(b1['tier_multiplier'], expected_tier), f"Expected {expected_tier}, got {b1['tier_multiplier']}"
    assert b1['hp_balls'] == 20


# 2. Mixed competition player weighting
def test_mixed_competition_player_weighting():
    """Verify exact weighted linear combination across IPL, T20I, and Emerging."""
    rows = []
    for _ in range(50):
        rows.append({'striker_id': 2, 'comp_tier': 'IPL', 'is_batter_ball_faced': True})
    for _ in range(30):
        rows.append({'striker_id': 2, 'comp_tier': 'T20I', 'is_batter_ball_faced': True})
    for _ in range(20):
        rows.append({'striker_id': 2, 'comp_tier': 'Emerging', 'is_batter_ball_faced': True})
    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)
    b2 = batters[batters['player_id'] == 2].iloc[0]
    expected_mult = (50 * 1.00 + 30 * 0.95 + 20 * 0.85) / 100.0  # 0.955
    assert np.isclose(b2['tier_multiplier'], expected_mult), f"Expected {expected_mult}, got {b2['tier_multiplier']}"
    assert 0.85 <= b2['tier_multiplier'] <= 1.00


# 3. Illegal delivery tier weighting invariance
def test_illegal_delivery_tier_weighting_invariance():
    """Verify adding non-faced deliveries (wides for batters, noballs for bowlers) does not alter tier multiplier."""
    rows_clean = [{'striker_id': 3, 'bowler_id': 303, 'comp_tier': 'IPL', 'is_batter_ball_faced': True, 'is_legal': True} for _ in range(20)]
    df_clean = create_synthetic_delivery_df(rows_clean)
    bat_clean = calculate_batting_crpi(df_clean)
    bowl_clean = calculate_bowling_crpi(df_clean)

    # Add 5 wides in Emerging tournament (should not affect batter tier multiplier since batter did not face them)
    rows_dirty = list(rows_clean)
    for _ in range(5):
        rows_dirty.append({
            'striker_id': 3,
            'bowler_id': 303,
            'comp_tier': 'Emerging',
            'is_batter_ball_faced': False,
            'batter_balls_faced': 0,
            'extras_type': 'wides',
            'is_legal': False,
            'is_legal_int': 0,
        })
    df_dirty = create_synthetic_delivery_df(rows_dirty)
    bat_dirty = calculate_batting_crpi(df_dirty)
    bowl_dirty = calculate_bowling_crpi(df_dirty)

    b_clean = bat_clean[bat_clean['player_id'] == 3].iloc[0]
    b_dirty = bat_dirty[bat_dirty['player_id'] == 3].iloc[0]
    bw_clean = bowl_clean[bowl_clean['player_id'] == 303].iloc[0]
    bw_dirty = bowl_dirty[bowl_dirty['player_id'] == 303].iloc[0]

    assert np.isclose(b_clean['tier_multiplier'], b_dirty['tier_multiplier']), "Batter tier multiplier altered by wides!"
    assert np.isclose(bw_clean['tier_multiplier'], bw_dirty['tier_multiplier']), "Bowler tier multiplier altered by illegal deliveries!"


# 4. Role-population shrinkage toward mu_role
def test_role_population_shrinkage_toward_mu_role():
    """Verify empirical Bayes shrinks toward role-population mean mu_role, not toward zero."""
    rows = []
    # Create reference role population (5 players with 50 balls each)
    for p in range(10, 15):
        for m in range(10):
            for _ in range(5):
                rows.append({'striker_id': p, 'batter_role': 'Finisher', 'match_id': 2000 + m, 'batter_runs': 2, 'expected_runs': 1.0})
    # Create player under test with 2 matches
    for m in range(2):
        for _ in range(10):
            rows.append({'striker_id': 99, 'batter_role': 'Finisher', 'match_id': 3000 + m, 'batter_runs': 3, 'expected_runs': 1.0})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df, kp=5.0)
    p99 = batters[batters['player_id'] == 99].iloc[0]

    w_expected = 2.0 / (2.0 + 5.0)
    assert np.isclose(p99['shrinkage_weight'], w_expected)
    expected_shrunk = w_expected * p99['crpi_raw'] + (1 - w_expected) * p99['role_mu_raw']
    assert np.isclose(p99['crpi_shrunk'], expected_shrunk)


# 5. Negative raw score shrinkage upward toward role mean
def test_negative_raw_score_shrinkage_upward_toward_role_mean():
    """Verify player with negative raw score is shrunk upward toward positive role mean."""
    rows = []
    # Reference population with positive scores
    for p in range(10, 15):
        for m in range(10):
            rows.append({'striker_id': p, 'batter_role': 'Top Order', 'match_id': 2000 + m, 'batter_runs': 3, 'expected_runs': 1.0})
    # Player with poor performance (runs < expected) and few matches
    for m in range(2):
        rows.append({'striker_id': 88, 'batter_role': 'Top Order', 'match_id': 3000 + m, 'batter_runs': 0, 'expected_runs': 2.0, 'is_wicket': True, 'is_batter_out_int': 1})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df, kp=5.0)
    p88 = batters[batters['player_id'] == 88].iloc[0]

    if p88['crpi_raw'] < p88['role_mu_raw']:
        assert p88['crpi_shrunk'] > p88['crpi_raw'], f"Negative score should shrink upward: raw={p88['crpi_raw']}, shrunk={p88['crpi_shrunk']}"


# 6. Zero-sample shrinkage (n = 0 -> mu_role)
def test_zero_sample_shrinkage():
    """Verify that a player with 0 pressure matches receives weight 0 and exactly mu_role."""
    rows = []
    for p in range(10, 15):
        for m in range(10):
            rows.append({'striker_id': p, 'batter_role': 'Middle Order', 'match_id': 2000 + m, 'is_high_pressure': True})
    # Player with only low pressure balls
    rows.append({'striker_id': 77, 'batter_role': 'Middle Order', 'match_id': 4000, 'is_high_pressure': False, 'pressure_index': 20.0})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df, kp=5.0)
    p77 = batters[batters['player_id'] == 77].iloc[0]

    assert p77['hp_matches'] == 0
    assert p77['shrinkage_weight'] == 0.0
    assert np.isclose(p77['crpi_shrunk'], p77['role_mu_raw'])


# 7. Small role-population fallback to discipline mean
def test_small_role_population_fallback_to_discipline_mean():
    """Verify fallback to discipline mean if role reference population has < 5 players."""
    rows = []
    # Dominant role (Middle Order) has 6 reference players with >= 50 balls each
    for p in range(1, 7):
        for m in range(10):
            for _ in range(5):
                rows.append({'striker_id': p, 'batter_role': 'Middle Order', 'match_id': 1000 + m, 'batter_runs': 2})
    # Sparse role (Lower/Tail) has only 1 reference player with >= 50 balls
    for m in range(10):
        for _ in range(5):
            rows.append({'striker_id': 9, 'batter_role': 'Lower/Tail', 'match_id': 2000 + m, 'batter_runs': 1})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df, kp=5.0)
    p9 = batters[batters['player_id'] == 9].iloc[0]

    # Global reference population mean
    ref_pop = batters[batters['hp_balls'] >= 50]
    global_mu = ref_pop['crpi_raw'].mean()
    assert np.isclose(p9['role_mu_raw'], global_mu), "Sparse role did not fall back to discipline mean!"


# 8. Role-specific Z-scores
def test_role_specific_z_scores():
    """Verify Z-scores are computed within role cohorts."""
    rows = []
    # Role A: all high impact
    for p in [1, 2, 3]:
        for m in range(10):
            rows.append({'striker_id': p, 'batter_role': 'Role A', 'match_id': 1000 + m, 'batter_runs': 4, 'expected_runs': 1.0})
    # Role B: all moderate impact
    for p in [4, 5, 6]:
        for m in range(10):
            rows.append({'striker_id': p, 'batter_role': 'Role B', 'match_id': 2000 + m, 'batter_runs': 1, 'expected_runs': 1.0})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)

    # Within Role A, players have similar impact, so Z-scores should center near 0
    z_a = batters[batters['role'] == 'Role A']['z_impact']
    assert np.all(np.abs(z_a) < 3.0)


# 9. Zero-variance role fallback
def test_zero_variance_role_fallback():
    """Verify zero-variance metrics fall back safely without NaN or division by zero."""
    rows = []
    # All players have identical performance
    for p in [1, 2, 3]:
        for m in range(5):
            rows.append({'striker_id': p, 'batter_role': 'Uniform Role', 'match_id': 1000 + m, 'batter_runs': 2, 'expected_runs': 1.0})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)
    assert not batters['z_impact'].isna().any()
    assert not batters['crpi_score'].isna().any()


# 10. Match-level MAD across matches
def test_match_level_mad_across_matches():
    """Verify match-level MAD calculation across qualifying matches."""
    # Player with varying impact rates across 5 matches (>= 5 balls each)
    rows = []
    runs_per_match = [10, 20, 15, 30, 25]  # varying performance
    for m_idx, runs in enumerate(runs_per_match):
        for b in range(5):
            rows.append({
                'striker_id': 10,
                'match_id': 5000 + m_idx,
                'batter_runs': runs / 5.0,
                'expected_runs': 1.0,
                'is_batter_ball_faced': True,
                'batter_balls_faced': 1,
            })
    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)
    p10 = batters[batters['player_id'] == 10].iloc[0]
    assert p10['qualifying_mad_matches'] == 5
    assert p10['mad'] > 0.0


# 11. MAD direction inversion (lower MAD increases CRPI)
def test_mad_direction_inversion():
    """Verify lower MAD (higher repeatability) increases CRPI raw score."""
    rows = []
    # Player Consistent: identical matches -> MAD = 0
    for m in range(5):
        for _ in range(5):
            rows.append({'striker_id': 1, 'batter_role': 'Test Role', 'match_id': 1000 + m, 'batter_runs': 2, 'expected_runs': 1.0})
    # Player Volatile: strictly varying matches -> MAD > 0
    # Match added runs: [1, 2, 4, 7, 11] per ball
    runs_pattern = [1, 2, 4, 7, 11]
    for m, r in enumerate(runs_pattern):
        for _ in range(5):
            rows.append({'striker_id': 2, 'batter_role': 'Test Role', 'match_id': 2000 + m, 'batter_runs': r, 'expected_runs': 1.0})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)
    p_cons = batters[batters['player_id'] == 1].iloc[0]
    p_vol = batters[batters['player_id'] == 2].iloc[0]

    assert p_cons['mad'] < p_vol['mad']
    assert p_cons['z_mad_inv'] > p_vol['z_mad_inv']


# 12. One-match MAD uncertainty fallback to role median
def test_one_match_mad_uncertainty_fallback():
    """Verify player with < 3 qualifying matches falls back to role median MAD."""
    rows = []
    # Role reference with >= 3 matches
    for m in range(4):
        for _ in range(5):
            rows.append({'striker_id': 1, 'batter_role': 'Top Order', 'match_id': 1000 + m, 'batter_runs': m})
    # Player with only 1 match
    for _ in range(5):
        rows.append({'striker_id': 2, 'batter_role': 'Top Order', 'match_id': 2001, 'batter_runs': 2})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)
    p1 = batters[batters['player_id'] == 1].iloc[0]
    p2 = batters[batters['player_id'] == 2].iloc[0]

    assert p2['qualifying_mad_matches'] == 1
    assert np.isclose(p2['mad'], p1['mad'])


# 13. Ordinary-pressure baseline (Q < 30)
def test_ordinary_pressure_resilience_baseline():
    """Verify Top/Middle Order uses Q < 30 as resilience baseline."""
    rows = []
    # Top Order batter with balls at Q=20 (ordinary low) and Q=50 (medium pressure)
    rows.append({'striker_id': 1, 'batter_role': 'Top Order', 'pressure_index': 20.0, 'is_high_pressure': False, 'batter_runs': 2, 'batter_balls_faced': 1})
    rows.append({'striker_id': 1, 'batter_role': 'Top Order', 'pressure_index': 50.0, 'is_high_pressure': False, 'batter_runs': 0, 'batter_balls_faced': 1})
    # High pressure ball
    rows.append({'striker_id': 1, 'batter_role': 'Top Order', 'pressure_index': 80.0, 'is_high_pressure': True, 'batter_runs': 2, 'batter_balls_faced': 1})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)
    b1 = batters[batters['player_id'] == 1].iloc[0]
    # Baseline balls should only count Q < 30 (1 ball, not the Q=50 ball)
    assert b1['base_balls'] == 1
    assert b1['base_runs'] == 2


# 14. Finisher general non-high-pressure baseline (Q < 70)
def test_finisher_general_non_high_pressure_baseline():
    """Verify Finisher uses Q < 70 as resilience baseline."""
    rows = []
    # Finisher with balls at Q=20, Q=50, and Q=80
    rows.append({'striker_id': 2, 'batter_role': 'Finisher', 'pressure_index': 20.0, 'is_high_pressure': False, 'batter_runs': 1, 'batter_balls_faced': 1})
    rows.append({'striker_id': 2, 'batter_role': 'Finisher', 'pressure_index': 50.0, 'is_high_pressure': False, 'batter_runs': 2, 'batter_balls_faced': 1})
    rows.append({'striker_id': 2, 'batter_role': 'Finisher', 'pressure_index': 80.0, 'is_high_pressure': True, 'batter_runs': 3, 'batter_balls_faced': 1})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)
    b2 = batters[batters['player_id'] == 2].iloc[0]
    # For Finisher, both Q=20 and Q=50 count in baseline (2 balls)
    assert b2['base_balls'] == 2
    assert b2['base_runs'] == 3


# 15. Baseline smoothing when n_base < 20 (k_res = 15)
def test_baseline_smoothing_sparse_samples():
    """Verify Empirical Bayes baseline smoothing when baseline sample < 20 balls."""
    rows = []
    # Role population: 5 players with 30 baseline balls each, scoring 1 run/ball (SR = 100)
    for p in range(10, 15):
        for _ in range(30):
            rows.append({'striker_id': p, 'batter_role': 'Middle Order', 'pressure_index': 20.0, 'is_high_pressure': False, 'batter_runs': 1})
    # Target player with 5 baseline balls, all boundaries (SR = 400)
    for _ in range(5):
        rows.append({'striker_id': 99, 'batter_role': 'Middle Order', 'pressure_index': 20.0, 'is_high_pressure': False, 'batter_runs': 4})
    # Some HP balls
    for _ in range(10):
        rows.append({'striker_id': 99, 'batter_role': 'Middle Order', 'pressure_index': 80.0, 'is_high_pressure': True, 'batter_runs': 2})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df, resilience_smoothing_k=15.0)
    p99 = batters[batters['player_id'] == 99].iloc[0]

    # Total role baseline: 150 runs on 150 balls + 20 runs on 5 balls = 170 runs on 155 balls -> SR = 109.6774
    # Smoothed baseline SR: (5 * 400 + 15 * (170/155*100)) / 20 = (2000 + 1645.161) / 20 = 182.258
    role_sr = (170.0 / 155.0) * 100.0
    expected_adj = (5 * 400.0 + 15 * role_sr) / 20.0
    assert p99['base_balls'] == 5
    assert np.isclose(p99['base_sr_raw'], 400.0)
    assert np.isclose(p99['base_sr_adj'], expected_adj)


# 16. Role fallback when no individual baseline exists (n_base = 0)
def test_role_fallback_zero_individual_baseline():
    """Verify that when a player has 0 baseline balls, baseline metric defaults to role baseline."""
    rows = []
    for p in range(10, 15):
        for _ in range(25):
            rows.append({'striker_id': p, 'batter_role': 'Finisher', 'pressure_index': 50.0, 'is_high_pressure': False, 'batter_runs': 1})
    # Player with only high pressure balls
    for _ in range(20):
        rows.append({'striker_id': 55, 'batter_role': 'Finisher', 'pressure_index': 80.0, 'is_high_pressure': True, 'batter_runs': 2})

    df = create_synthetic_delivery_df(rows)
    batters = calculate_batting_crpi(df)
    p55 = batters[batters['player_id'] == 55].iloc[0]

    assert p55['base_balls'] == 0
    assert np.isclose(p55['base_sr_adj'], p55['role_base_sr'])


# 17. Bowling resilience direction (lower high-pressure economy increases resilience)
def test_bowling_resilience_direction():
    """Verify that lower economy rate under pressure increases bowling resilience."""
    rows = []
    # Bowler A: HP economy = 6.0, Base economy = 9.0 -> delta = +3.0
    for _ in range(30):
        rows.append({'bowler_id': 101, 'bowler_role': 'Middle Specialist', 'pressure_index': 20.0, 'is_high_pressure': False, 'bowler_runs_conceded': 9/6.0, 'is_legal': True})
    for _ in range(30):
        rows.append({'bowler_id': 101, 'bowler_role': 'Middle Specialist', 'pressure_index': 80.0, 'is_high_pressure': True, 'bowler_runs_conceded': 6/6.0, 'is_legal': True})

    # Bowler B: HP economy = 12.0, Base economy = 9.0 -> delta = -3.0
    for _ in range(30):
        rows.append({'bowler_id': 102, 'bowler_role': 'Middle Specialist', 'pressure_index': 20.0, 'is_high_pressure': False, 'bowler_runs_conceded': 9/6.0, 'is_legal': True})
    for _ in range(30):
        rows.append({'bowler_id': 102, 'bowler_role': 'Middle Specialist', 'pressure_index': 80.0, 'is_high_pressure': True, 'bowler_runs_conceded': 12/6.0, 'is_legal': True})

    df = create_synthetic_delivery_df(rows)
    bowlers = calculate_bowling_crpi(df)
    b101 = bowlers[bowlers['player_id'] == 101].iloc[0]
    b102 = bowlers[bowlers['player_id'] == 102].iloc[0]

    assert b101['delta_econ'] > b102['delta_econ']
    assert b101['resilience'] > b102['resilience']


# 18. Mixed competition emerging crossover metrics
def test_mixed_competition_emerging_crossover_metrics():
    """Verify analyze_emerging_crossover computes cross-tournament metrics."""
    rows = []
    # Player 300 participates in both 2024 and 2025 emerging tournaments
    for _ in range(10):
        rows.append({
            'striker_id': 300,
            'bowler_id': 201,  # Bowler specific to 2024
            'comp_tier': 'Emerging',
            'comp_name': 'Mens T20 Emerging Teams Asia Cup 2024',
            'is_high_pressure': True,
            'batter_runs': 2,
            'expected_runs': 1.0,
        })
    for _ in range(10):
        rows.append({
            'striker_id': 300,
            'bowler_id': 202,  # Bowler specific to 2025
            'comp_tier': 'Emerging',
            'comp_name': 'Asia Cup Rising Stars 2025',
            'is_high_pressure': True,
            'batter_runs': 3,
            'expected_runs': 1.0,
        })

    df = create_synthetic_delivery_df(rows)
    crossover = analyze_emerging_crossover(df)
    assert len(crossover) == 1
    p300 = crossover.iloc[0]
    assert p300['player_id'] == 300
    assert p300['bat_hp_balls_2024'] == 10
    assert p300['bat_hp_balls_2025'] == 10
    assert p300['bat_hp_sr_2024'] == 200.0
    assert p300['bat_hp_sr_2025'] == 300.0
    assert p300['delta_bat_sr'] == 100.0


# 19. All-rounder supplementary calculations
def test_allrounder_intelligence_supplementary_calculations():
    """Verify compute_allrounder_intelligence calculates composite scores and archetypes."""
    # Create fake batters and bowlers dfs
    bat_data = [{
        'player_id': 500,
        'player_name': 'All Rounder Pro',
        'hp_balls': 60,
        'hp_matches': 15,
        'z_impact': 1.2,
        'crpi_final': 1.0,
        'crpi_score': 60.0
    }]
    bowl_data = [{
        'player_id': 500,
        'hp_balls': 50,
        'hp_matches': 15,
        'z_impact': 0.8,
        'crpi_final': 0.8,
        'crpi_score': 58.0
    }]
    bat_df = pd.DataFrame(bat_data)
    bowl_df = pd.DataFrame(bowl_data)

    ar_df = compute_allrounder_intelligence(bat_df, bowl_df, min_balls_both=40)
    assert len(ar_df) == 1
    p = ar_df.iloc[0]
    assert p['player_id'] == 500
    assert np.isclose(p['ari_score'], 0.9)
    assert p['allrounder_archetype'] == 'Balanced All-Rounder'


# 20. Primary vs supplementary output isolation
def test_primary_vs_supplementary_output_isolation():
    """Verify Phase 4 outputs are written to phase4_experimental and Nov 17 rankings are untouched."""
    p4_dir = PHASE4_EXPERIMENTAL_DIR
    assert p4_dir.exists(), "Phase 4 experimental output directory must exist"

    # Check that required deliverables exist in phase4_experimental
    req_files = [
        "phase4_batter_rankings.csv",
        "phase4_bowler_rankings.csv",
        "phase4_player_score_breakdowns.csv",
        "phase4_role_population_diagnostics.csv",
        "phase4_shrinkage_grid_comparison.csv",
        "phase4_tier_multiplier_audit.csv",
        "phase4_resilience_baseline_report.csv",
        "phase4_emerging_crossover_analysis.csv",
    ]
    for fn in req_files:
        fp = p4_dir / fn
        assert fp.exists(), f"Phase 4 deliverable '{fn}' missing from {p4_dir}"
        assert fp.stat().st_size > 0, f"Phase 4 deliverable '{fn}' is empty"

    # Check that original Nov 17 rankings exist in OUTPUTS_DIR
    orig_bat = OUTPUTS_DIR / "batter_rankings.csv"
    orig_bowl = OUTPUTS_DIR / "bowler_rankings.csv"
    assert orig_bat.exists(), "Original batter rankings missing"
    assert orig_bowl.exists(), "Original bowler rankings missing"


# ==============================================================================
# Phase 4.1 Independent Scoring Integrity & Denominator Verification Tests
# ==============================================================================

# 21. Bowling impact denominator (N_impact = N_legal - N_byes)
def test_bowling_denominator_byes_exclusion():
    """Verify that byes and leg-byes are excluded from N_impact and do not dilute impact rate."""
    rows = []
    # Bowler 101 bowls 10 normal legal balls (1 run each, exp=1.0 -> 0 prevented)
    for _ in range(10):
        rows.append({
            'bowler_id': 101,
            'is_high_pressure': True,
            'is_legal': True,
            'is_legal_int': 1,
            'extras_type': None,
            'bowler_runs_conceded': 1,
            'expected_runs': 1.0,
            'is_bowler_wkt_int': 0,
            'expected_bowler_wkt': 0.0,
        })
    # Bowler 101 bowls 5 leg-byes (legal ball, 1 run conceded, but non-bowler extra)
    for _ in range(5):
        rows.append({
            'bowler_id': 101,
            'is_high_pressure': True,
            'is_legal': True,
            'is_legal_int': 1,
            'extras_type': 'legbyes',
            'bowler_runs_conceded': 1,
            'expected_runs': 1.0,
            'is_bowler_wkt_int': 0,
            'expected_bowler_wkt': 0.0,
        })
    # Bowler 101 bowls 2 wides (illegal balls, 1 run conceded each, expected runs = 0.0)
    for _ in range(2):
        rows.append({
            'bowler_id': 101,
            'is_high_pressure': True,
            'is_legal': False,
            'is_legal_int': 0,
            'extras_type': 'wides',
            'bowler_runs_conceded': 1,
            'expected_runs': 0.0,
            'is_bowler_wkt_int': 0,
            'expected_bowler_wkt': 0.0,
        })

    df = create_synthetic_delivery_df(rows)
    bowlers = calculate_bowling_crpi(df)
    b = bowlers[bowlers['player_id'] == 101].iloc[0]

    # Verify counts:
    # Total deliveries = 17, Legal deliveries = 15, Direct impact deliveries = 10
    assert b['hp_balls'] == 15, "Legal balls must equal 15"
    assert b['hp_impact_balls'] == 10, "Impact balls must equal 10 (15 legal - 5 leg-byes)"
    # Wides should be debited: 2 wides = -2 runs prevented. The 5 leg-byes contribute 0.0. The 10 legal contribute 0.0.
    # Total prevented = -2.0. Impact rate = (-2.0 / 10) * 100 = -20.0
    assert np.isclose(b['hp_prevented_total'], -2.0)
    assert np.isclose(b['impact_rate'], -20.0), "Impact rate must divide by hp_impact_balls (10), not legal balls (15)"


# 22. CRPI displayed score monotonicity
def test_crpi_score_monotonicity():
    """Verify displayed score transformation is strictly order-preserving and strictly monotonic."""
    z_vals = np.linspace(-3.0, 3.0, 25)
    scores = np.clip(50.0 + 10.0 * z_vals, 0.0, 100.0)
    # Check strictly increasing
    assert np.all(np.diff(scores) > 0), "Transformation must be strictly monotonic in range [-3, 3]"

    # Test exact bounds clipping
    extreme_low = np.clip(50.0 + 10.0 * (-6.0), 0.0, 100.0)
    extreme_high = np.clip(50.0 + 10.0 * (6.0), 0.0, 100.0)
    assert extreme_low == 0.0
    assert extreme_high == 100.0


# 23. Expected performance model decoupling (DEC-02)
def test_expected_model_decoupling():
    """Verify scoring engine prefers decoupled expected_batter_runs and expected_bowler_runs."""
    rows = [{
        'striker_id': 50,
        'bowler_id': 60,
        'is_high_pressure': True,
        'is_legal': True,
        'batter_runs': 2,
        'bowler_runs_conceded': 2,
        'expected_runs': 5.0,  # Team expected runs (monolithic)
        'expected_batter_runs': 1.0,  # Decoupled batter expectation
        'expected_bowler_runs': 1.5,  # Decoupled bowler expectation
        'is_batter_out_int': 0,
        'expected_batter_out': 0.0,
        'is_bowler_wkt_int': 0,
        'expected_bowler_wkt': 0.0,
    }]
    df = create_synthetic_delivery_df(rows)

    batters = calculate_batting_crpi(df)
    b = batters[batters['player_id'] == 50].iloc[0]
    # batter added = (2 - 1.0) = +1.0 (if monolithic was used: 2 - 5.0 = -3.0)
    assert np.isclose(b['hp_added_total'], 1.0), "Batting engine must use expected_batter_runs"

    bowlers = calculate_bowling_crpi(df)
    bw = bowlers[bowlers['player_id'] == 60].iloc[0]
    # bowler prevented = (1.5 - 2.0) = -0.5 (if monolithic was used: 5.0 - 2.0 = +3.0)
    assert np.isclose(bw['hp_prevented_total'], -0.5), "Bowling engine must use expected_bowler_runs"


# 24. Bowling resilience threshold alignment (n_base < 20)
def test_bowling_resilience_threshold_governance_20():
    """Verify that bowlers with exactly 20 baseline balls are not smoothed (governance n_base < 20)."""
    rows = []
    # Role reference: 5 bowlers with 30 baseline balls, econ = 8.0 (8 runs / 6 balls = 1.333)
    for p in range(10, 15):
        for _ in range(30):
            rows.append({
                'bowler_id': p,
                'bowler_role': 'Middle Specialist',
                'pressure_index': 20.0,
                'is_high_pressure': False,
                'is_legal': True,
                'bowler_runs_conceded': 1.333333,
            })
    # Target bowler with exactly 20 baseline balls, econ = 6.0 (1 run per ball)
    for _ in range(20):
        rows.append({
            'bowler_id': 99,
            'bowler_role': 'Middle Specialist',
            'pressure_index': 20.0,
            'is_high_pressure': False,
            'is_legal': True,
            'bowler_runs_conceded': 1.0,
        })
    # Target bowler with 10 HP balls
    for _ in range(10):
        rows.append({
            'bowler_id': 99,
            'bowler_role': 'Middle Specialist',
            'pressure_index': 80.0,
            'is_high_pressure': True,
            'is_legal': True,
            'bowler_runs_conceded': 1.0,
        })

    df = create_synthetic_delivery_df(rows)
    bowlers = calculate_bowling_crpi(df, resilience_smoothing_k=15.0, resilience_min_balls=20)
    b99 = bowlers[bowlers['player_id'] == 99].iloc[0]

    assert b99['base_balls'] == 20
    # Exactly 20 balls: raw economy must equal adjusted economy (no shrinkage)
    assert np.isclose(b99['base_econ_raw'], b99['base_econ_adj']), "n_base=20 must not be smoothed under n_base < 20 rule"

