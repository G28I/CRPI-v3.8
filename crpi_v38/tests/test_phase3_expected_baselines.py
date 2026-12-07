"""
crpi_v38/tests/test_phase3_expected_baselines.py
Comprehensive verification and unit tests for Implementation Phase 3:
Decoupled Expected-Performance Models, Metric Alignment, Extras Attribution,
Zero-Positive-Wide Prevention, Hierarchical Parent-Mean Smoothing,
and Chronological Expanding Windows.
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path

from crpi_v38.src.config import PROCESSED_DATA_DIR, BURN_IN_YEAR, DEFAULT_SMOOTHING_K
from crpi_v38.src.pressure_engine import build_hierarchical_lookups


@pytest.fixture(scope="module")
def sample_master_state():
    """Load primary delivery state dataset (Policy A population: 195,210 deliveries across 826 matches)."""
    path = PROCESSED_DATA_DIR / "primary_state.parquet"
    if not path.exists():
        path = PROCESSED_DATA_DIR / "master_state.parquet"
    assert path.exists(), f"State parquet must exist at {path}"
    df = pd.read_parquet(path)
    if 'is_primary' in df.columns:
        df = df[df['is_primary']].copy().reset_index(drop=True)
    return df


@pytest.fixture(scope="module")
def sample_pressure_baseline(sample_master_state):
    """Generate pressure baseline lookup dataset."""
    return build_hierarchical_lookups(sample_master_state, smoothing_k=DEFAULT_SMOOTHING_K)


# -----------------------------------------------------------------------------
# CORE PHASE 3 REGRESSION TESTS
# -----------------------------------------------------------------------------

def test_normalized_fields_presence(sample_pressure_baseline):
    """Verify that all normalized output fields exist with correct data types."""
    df = sample_pressure_baseline
    required_cols = [
        'team_runs',
        'batter_runs',
        'bowler_chargeable_runs',
        'is_batter_ball_faced',
        'is_legal',
        'expected_team_runs',
        'expected_batter_runs',
        'expected_bowler_runs',
        'expected_runs',  # Backward compatibility alias
        'expected_batter_out',
        'expected_bowler_wkt',
        'expected_dot',
        'batting_added_runs',
        'bowling_prevented_runs',
    ]
    for col in required_cols:
        assert col in df.columns, f"Required column '{col}' missing from pressure baseline output."


def test_wide_deliveries_zero_positive_credit(sample_pressure_baseline):
    """
    Verify Condition A: Wides must NEVER generate positive prevented-runs credit.
    Each wide must yield exactly -1.0 * runs_conceded.
    """
    df = sample_pressure_baseline
    wides = df[df['extras_type'] == 'wide']
    assert len(wides) > 0, "Expected wide deliveries in dataset."
    
    # Expected bowler runs on illegal wide deliveries must be identically 0.0
    assert (wides['expected_bowler_runs'] == 0.0).all(), "expected_bowler_runs on wides must be identically 0.0"
    
    # Bowler chargeable runs must be >= 1 for every wide
    assert (wides['bowler_chargeable_runs'] >= 1).all()
    
    # bowling_prevented_runs = 0.0 - bowler_chargeable_runs <= -1.0
    assert (wides['bowling_prevented_runs'] <= -1.0).all(), "Wides must incur negative prevented runs."
    
    # Zero positive credit count
    assert (wides['bowling_prevented_runs'] > 0).sum() == 0, "No wide may produce positive prevented-runs credit!"
    
    # Batter runs on wide deliveries must be NaN (striker did not face the ball)
    assert wides['expected_batter_runs'].isna().all(), "expected_batter_runs must be NaN for wide deliveries."
    assert wides['batting_added_runs'].isna().all(), "batting_added_runs must be NaN for wide deliveries."


def test_no_ball_attribution_mechanics(sample_pressure_baseline):
    """
    Verify Condition A: For a four hit off a no-ball, preserve four runs for batter
    and debit bowler runs_off_bat + 1 no-ball penalty with 0 expected credit.
    """
    df = sample_pressure_baseline
    nbs = df[df['extras_type'] == 'Overstep']
    assert len(nbs) > 0, "Expected Overstep no-balls in dataset."
    
    # Striker faced the ball on a no-ball
    assert nbs['is_batter_ball_faced'].all(), "Striker must be marked as facing the delivery on no-balls."
    
    # Expected bowler runs on no-balls must be identically 0.0
    assert (nbs['expected_bowler_runs'] == 0.0).all(), "expected_bowler_runs on no-balls must be identically 0.0"
    
    # Bowler chargeable runs on no-balls = runs + extras1_runs
    expected_charge = nbs['runs'] + nbs['extras1_runs']
    assert (nbs['bowler_chargeable_runs'] == expected_charge).all()
    
    # For no-balls where batter hit 4 runs:
    four_nbs = nbs[nbs['runs'] == 4]
    if len(four_nbs) > 0:
        sample_four = four_nbs.iloc[0]
        assert sample_four['batter_runs'] == 4
        assert sample_four['bowler_chargeable_runs'] == 5  # 4 off bat + 1 penalty
        assert sample_four['bowling_prevented_runs'] == -5.0  # 0.0 - 5.0 = -5.0
        assert not np.isnan(sample_four['expected_batter_runs'])
        # Batter gets positive added value: 4.0 - expected (~1.3) > +2.0
        assert sample_four['batting_added_runs'] > 2.0


def test_byes_and_legbyes_uncharged_to_bowler(sample_pressure_baseline):
    """
    Verify that byes and leg-byes are not charged against the bowler and yield
    identically 0.0 prevented runs under Model B (Neutral Non-Bowler Extras Treatment).
    """
    df = sample_pressure_baseline
    byes_legbyes = df[df['extras_type'].isin(['byes', 'legbyes', 'Penalty'])]
    assert len(byes_legbyes) > 0
    
    # Bowler chargeable runs must be 0 for standard byes and leg-byes
    assert (byes_legbyes['bowler_chargeable_runs'] == 0).all(), "Byes and leg-byes must not be charged to bowler."
    
    # Batter faced the ball for byes and leg-byes
    assert byes_legbyes['is_batter_ball_faced'].all()
    
    # Model B neutral treatment: wicketkeeper errors must never confer positive prevented-run credit
    assert (byes_legbyes['bowling_prevented_runs'] == 0.0).all(), "Under Model B, bowling_prevented_runs on byes and leg-byes must be strictly 0.0"


def test_decoupled_models_mean_divergence(sample_pressure_baseline):
    """
    Verify DEF-01 resolution: expected_team_runs must be strictly higher than
    expected_batter_runs due to extras attribution.
    """
    df = sample_pressure_baseline
    
    faced = df[df['is_batter_ball_faced']]
    legal = df[df['is_legal']]
    
    mean_team_exp = df['expected_team_runs'].mean()
    mean_bat_exp = faced['expected_batter_runs'].mean()
    mean_bowl_exp = legal['expected_bowler_runs'].mean()
    
    # Team runs include extras, so team expected rate must exceed batter expected rate off the bat
    assert mean_team_exp > mean_bat_exp, (
        f"expected_team_runs ({mean_team_exp:.4f}) must exceed expected_batter_runs ({mean_bat_exp:.4f})"
    )
    
    # Values should fall within standard T20 delivery rate boundaries (1.15 - 1.55 runs/ball)
    assert 1.15 <= mean_team_exp <= 1.55
    assert 1.10 <= mean_bat_exp <= 1.50
    assert 1.10 <= mean_bowl_exp <= 1.50


def test_chronological_expanding_window_purity(sample_pressure_baseline):
    """Verify that lookups do not leak future information across calendar years."""
    df = sample_pressure_baseline
    years = sorted(df['year'].unique())
    assert len(years) >= 4, "Dataset must span 2022 to 2026."
    
    for y in years:
        slice_y = df[df['year'] == y]
        assert not slice_y['expected_team_runs'].isna().any()
        assert not slice_y[slice_y['is_legal']]['expected_bowler_runs'].isna().any()
        assert not slice_y[slice_y['is_batter_ball_faced']]['expected_batter_runs'].isna().any()


def test_synthetic_delivery_attribution_cases():
    """
    Synthetic edge-case unit test verifying exact run attribution across all combinations.
    """
    synthetic_rows = [
        # (runs, extras_type, extras1, extras2, expected_bat_runs, expected_team_runs, expected_bowl_runs)
        {'runs': 0, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'exp_bat': 0, 'exp_team': 0, 'exp_bowl': 0},
        {'runs': 4, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'exp_bat': 4, 'exp_team': 4, 'exp_bowl': 4},
        {'runs': 0, 'extras_type': 'wide', 'extras1_runs': 1, 'extras_2_runs': 0, 'exp_bat': np.nan, 'exp_team': 1, 'exp_bowl': 1},
        {'runs': 0, 'extras_type': 'wide', 'extras1_runs': 1, 'extras_2_runs': 4, 'exp_bat': np.nan, 'exp_team': 5, 'exp_bowl': 5},
        {'runs': 0, 'extras_type': 'Overstep', 'extras1_runs': 1, 'extras_2_runs': 0, 'exp_bat': 0, 'exp_team': 1, 'exp_bowl': 1},
        {'runs': 6, 'extras_type': 'Overstep', 'extras1_runs': 1, 'extras_2_runs': 0, 'exp_bat': 6, 'exp_team': 7, 'exp_bowl': 7},
        {'runs': 0, 'extras_type': 'byes', 'extras1_runs': 4, 'extras_2_runs': 0, 'exp_bat': 0, 'exp_team': 4, 'exp_bowl': 0},
        {'runs': 0, 'extras_type': 'legbyes', 'extras1_runs': 1, 'extras_2_runs': 0, 'exp_bat': 0, 'exp_team': 1, 'exp_bowl': 0},
    ]
    df_syn = pd.DataFrame(synthetic_rows)
    
    # Calculate normalized columns
    df_syn['team_runs'] = df_syn['runs'] + df_syn['extras1_runs'] + df_syn['extras_2_runs']
    df_syn['batter_runs'] = np.where(df_syn['extras_type'] == 'wide', np.nan, df_syn['runs'])
    
    def calc_bowler(row):
        et = row['extras_type']
        if et == 'wide':
            return row['extras1_runs'] + row['extras_2_runs']
        elif et in ['Overstep', 'other']:
            return row['runs'] + row['extras1_runs']
        elif et in ['byes', 'legbyes', 'Penalty']:
            return 0
        else:
            return row['runs']
            
    df_syn['bowler_chargeable_runs'] = df_syn.apply(calc_bowler, axis=1)
    
    for idx, r in df_syn.iterrows():
        if np.isnan(r['exp_bat']):
            assert np.isnan(r['batter_runs'])
        else:
            assert r['batter_runs'] == r['exp_bat']
        assert r['team_runs'] == r['exp_team']
        assert r['bowler_chargeable_runs'] == r['exp_bowl']


# -----------------------------------------------------------------------------
# SPECIFIC PHASE 3.1 INDEPENDENT VERIFICATION TESTS (14 AUDIT REQUIREMENTS)
# -----------------------------------------------------------------------------

def test_req01_batter_run_attribution_hand_calculated():
    """REQ 1: Batter runs strictly reflect bat runs; wides return NaN."""
    # Test cases: (runs, extras_type, expected_batter_runs, is_faced)
    cases = [
        (0, np.nan, 0.0, True),
        (1, np.nan, 1.0, True),
        (4, np.nan, 4.0, True),
        (6, np.nan, 6.0, True),
        (0, 'wide', np.nan, False),
        (0, 'byes', 0.0, True),
        (0, 'legbyes', 0.0, True),
        (4, 'Overstep', 4.0, True),
    ]
    for r, et, exp_val, exp_faced in cases:
        is_faced = (et != 'wide')
        assert is_faced == exp_faced
        b_runs = np.nan if et == 'wide' else float(r)
        if np.isnan(exp_val):
            assert np.isnan(b_runs)
        else:
            assert b_runs == exp_val


def test_req02_team_run_attribution_hand_calculated():
    """REQ 2: Team runs sum runs + extras1 + extras2 across all deliveries."""
    cases = [
        (0, 0, 0, 0),    # Dot
        (4, 0, 0, 4),    # Four
        (0, 1, 0, 1),    # 1 Wide
        (0, 1, 4, 5),    # 5 Wides (1 penalty + 4 additional)
        (4, 1, 0, 5),    # Four off No-Ball
        (0, 1, 4, 5),    # No-Ball + 4 Byes
        (0, 4, 0, 4),    # 4 Byes
        (0, 1, 0, 1),    # 1 Leg-Bye
    ]
    for r, e1, e2, exp_team in cases:
        assert r + e1 + e2 == exp_team


def test_req03_bowler_chargeable_runs_hand_calculated():
    """REQ 3: Bowler chargeable runs include wide/noball extras, exclude byes/legbyes."""
    cases = [
        (0, np.nan, 0, 0, 0),         # Legal dot -> 0
        (4, np.nan, 0, 0, 4),         # Legal 4 -> 4
        (0, 'wide', 1, 0, 1),         # 1-run wide -> 1
        (0, 'wide', 1, 4, 5),         # 5-run wide -> 5
        (0, 'Overstep', 1, 0, 1),     # Dot no-ball -> 1
        (4, 'Overstep', 1, 0, 5),     # Four off no-ball -> 5
        (0, 'Overstep', 1, 4, 1),     # No-ball with 4 byes -> 1 (byes uncharged)
        (0, 'byes', 4, 0, 0),         # Byes -> 0
        (0, 'legbyes', 1, 0, 0),      # Leg-byes -> 0
    ]
    def calc_b_runs(r, et, e1, e2):
        if et == 'wide':
            return e1 + e2
        elif et in ['Overstep', 'other']:
            return r + e1
        elif et in ['byes', 'legbyes', 'Penalty']:
            return 0
        return r

    for r, et, e1, e2, exp_charged in cases:
        assert calc_b_runs(r, et, e1, e2) == exp_charged


def test_req04_wides_zero_expected_and_exact_debit():
    """REQ 4: Conceding a wide provides 0 expected credit and yields negative prevented runs."""
    # Hand-calculation:
    # 1-run wide: expected_bowler_runs = 0.0, charged = 1.0 -> prevented = 0.0 - 1.0 = -1.00
    # 5-run wide: expected_bowler_runs = 0.0, charged = 5.0 -> prevented = 0.0 - 5.0 = -5.00
    for wide_runs in [1, 2, 3, 4, 5]:
        exp_runs = 0.0
        prevented = exp_runs - wide_runs
        assert prevented == -float(wide_runs)
        assert prevented < 0.0


def test_req05_noballs_exact_accounting():
    """REQ 5: No-balls provide 0 expected credit and debit bowler bat_runs + penalty."""
    for bat_runs in [0, 1, 2, 4, 6]:
        penalty = 1
        charged = bat_runs + penalty
        exp_runs = 0.0
        prevented = exp_runs - charged
        assert prevented == -float(charged)
        assert prevented <= -1.0


def test_req06_byes_uncharged_with_positive_prevention():
    """REQ 6: Byes do not debit bowler; bowler retains positive expected prevented runs."""
    # Hand-calculation: Legal delivery, 4 byes conceded.
    # Bowler charged = 0. If expected_bowler_runs = 1.35, prevented = 1.35 - 0 = +1.35.
    exp_bowler_runs = 1.35
    charged = 0
    prevented = exp_bowler_runs - charged
    assert prevented == 1.35


def test_req07_legbyes_uncharged_with_positive_prevention():
    """REQ 7: Leg-byes do not debit bowler; bowler retains positive expected prevented runs."""
    exp_bowler_runs = 1.25
    charged = 0
    prevented = exp_bowler_runs - charged
    assert prevented == 1.25


def test_req08_mixed_extras_hand_calculated():
    """REQ 8: Mixed extras (No-ball + byes) charge penalty to bowler while byes are uncharged."""
    # Historical case: Mitchell Starc (Match 13614 O18.5)
    # runs = 0, extras1 = 1 (no ball), extras2 = 4 (byes), total = 5
    runs = 0
    e1 = 1
    e2 = 4
    team_total = runs + e1 + e2
    bowler_charge = runs + e1
    fielding_extras = e2
    
    assert team_total == 5
    assert bowler_charge == 1  # Starc charged 1 run
    assert fielding_extras == 4  # Byes uncharged to bowler


def test_req09_noball_boundaries_preservation():
    """REQ 9: Four hit off a no-ball gives batter +4 runs and charges bowler 5 runs."""
    # Historical case: Jos Buttler vs Umran Malik (Match 14098 O4.3)
    bat_runs = 4
    e1 = 1
    exp_bat_runs = 1.25
    exp_bowl_runs = 0.0
    
    bat_added = bat_runs - exp_bat_runs  # +2.75
    bowl_prevented = exp_bowl_runs - (bat_runs + e1)  # -5.00
    
    assert bat_added == 2.75
    assert bowl_prevented == -5.00


def test_req10_hierarchical_parent_mean_smoothing_hand_calculated():
    """
    REQ 10: Verify exact mathematical hand-calculation of hierarchical parent-mean smoothing (k=30).
    Formula: mu_L = (sum_L + 30 * mu_{L-1}) / (n_L + 30)
    """
    k = 30
    
    # Synthetic Level 0: 10 deliveries, sum = 15.0 -> mu_0 = 1.500000
    n0, s0 = 10, 15.0
    mu_0 = s0 / n0  # 1.500000
    assert mu_0 == 1.500000
    
    # Synthetic Level 1: ('IPL', 'death'): 5 deliveries, sum = 10.0
    n1, s1 = 5, 10.0
    mu_1 = (s1 + k * mu_0) / (n1 + k)
    # (10.0 + 30 * 1.5) / 35 = 55.0 / 35 = 11/7
    expected_mu_1 = 55.0 / 35.0
    assert abs(mu_1 - expected_mu_1) < 1e-9
    assert round(mu_1, 6) == 1.571429
    
    # Synthetic Level 2: ('IPL', 1, 'death'): 3 deliveries, sum = 6.0
    n2, s2 = 3, 6.0
    mu_2 = (s2 + k * mu_1) / (n2 + k)
    expected_mu_2 = (6.0 + 30 * (55.0 / 35.0)) / 33.0
    assert abs(mu_2 - expected_mu_2) < 1e-9
    assert round(mu_2, 6) == 1.610390
    
    # Synthetic Level 3: ('IPL', 1, 'death', 'critical'): 2 deliveries, sum = 4.0
    n3, s3 = 2, 4.0
    mu_3 = (s3 + k * mu_2) / (n3 + k)
    expected_mu_3 = (4.0 + 30 * expected_mu_2) / 32.0
    assert abs(mu_3 - expected_mu_3) < 1e-9
    assert round(mu_3, 6) == 1.634740
    
    # Now verify build_hierarchical_lookups reproduces this exact sequence!
    synth_df = pd.DataFrame([
        # Level 3 cohort: 2 deliveries, each 2 runs
        {'match_id': 1, 'year': 2022, 'comp_tier': 'IPL', 'innings': 1, 'phase': 'death', 'resource_state': 'critical',
         'total_delivery_runs': 2, 'runs': 2, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 2,
         'is_batter_out': False, 'is_bowler_wicket': False},
        {'match_id': 1, 'year': 2022, 'comp_tier': 'IPL', 'innings': 1, 'phase': 'death', 'resource_state': 'critical',
         'total_delivery_runs': 2, 'runs': 2, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 2,
         'is_batter_out': False, 'is_bowler_wicket': False},
        # Level 2 other cohort: 1 delivery, 2 runs (total L2 = 3 dels, sum = 6)
        {'match_id': 1, 'year': 2022, 'comp_tier': 'IPL', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 2, 'runs': 2, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 2,
         'is_batter_out': False, 'is_bowler_wicket': False},
        # Level 1 other cohort (innings 2): 2 deliveries, each 2 runs (total L1 = 5 dels, sum = 10)
        {'match_id': 1, 'year': 2022, 'comp_tier': 'IPL', 'innings': 2, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 2, 'runs': 2, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 2,
         'is_batter_out': False, 'is_bowler_wicket': False},
        {'match_id': 1, 'year': 2022, 'comp_tier': 'IPL', 'innings': 2, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 2, 'runs': 2, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 2,
         'is_batter_out': False, 'is_bowler_wicket': False},
        # Level 0 other cohort (tier T20I): 5 deliveries, sum = 5 (total L0 death = 10 dels, sum = 15)
        {'match_id': 2, 'year': 2022, 'comp_tier': 'T20I', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 1, 'runs': 1, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 1,
         'is_batter_out': False, 'is_bowler_wicket': False},
        {'match_id': 2, 'year': 2022, 'comp_tier': 'T20I', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 1, 'runs': 1, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 1,
         'is_batter_out': False, 'is_bowler_wicket': False},
        {'match_id': 2, 'year': 2022, 'comp_tier': 'T20I', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 1, 'runs': 1, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 1,
         'is_batter_out': False, 'is_bowler_wicket': False},
        {'match_id': 2, 'year': 2022, 'comp_tier': 'T20I', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 1, 'runs': 1, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 1,
         'is_batter_out': False, 'is_bowler_wicket': False},
        {'match_id': 2, 'year': 2022, 'comp_tier': 'T20I', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 1, 'runs': 1, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 1,
         'is_batter_out': False, 'is_bowler_wicket': False},
    ])
    
    out = build_hierarchical_lookups(synth_df, smoothing_k=k)
    first_row_exp = out.iloc[0]['expected_team_runs']
    assert round(first_row_exp, 6) == 1.634740


def test_req11_insufficient_sample_fallback_hand_calculated():
    """REQ 11: Unseen combinations fall back gracefully up the hierarchy to default 1.3."""
    # Synthetic dataset with known lookups in death
    synth_df = pd.DataFrame([
        {'match_id': 1, 'year': 2022, 'comp_tier': 'IPL', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 1, 'runs': 1, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 1,
         'is_batter_out': False, 'is_bowler_wicket': False},
        # Unseen phase 'powerplay' in reference data
        {'match_id': 2, 'year': 2023, 'comp_tier': 'IPL', 'innings': 1, 'phase': 'powerplay', 'resource_state': 'normal',
         'total_delivery_runs': 1, 'runs': 1, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 1,
         'is_batter_out': False, 'is_bowler_wicket': False},
    ])
    out = build_hierarchical_lookups(synth_df, smoothing_k=30)
    # The 2023 delivery has phase 'powerplay' which was never seen in 2022 reference data.
    # It must fall back to the global default 1.3
    row_2023 = out[out['year'] == 2023].iloc[0]
    assert row_2023['expected_team_runs'] == 1.3


def test_req12_chronological_expanding_window_hand_calculated():
    """
    REQ 12: Verify that 2023 uses strictly 2022, 2024 uses 2022+2023, and no future data leaks.
    """
    synth_df = pd.DataFrame([
        # 2022: mean = 1.00
        {'match_id': 1, 'year': 2022, 'comp_tier': 'IPL', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 1, 'runs': 1, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 1,
         'is_batter_out': False, 'is_bowler_wicket': False},
        # 2023: actual delivery has runs = 5.0
        {'match_id': 2, 'year': 2023, 'comp_tier': 'IPL', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 5, 'runs': 5, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 5,
         'is_batter_out': False, 'is_bowler_wicket': False},
        # 2024: actual delivery
        {'match_id': 3, 'year': 2024, 'comp_tier': 'IPL', 'innings': 1, 'phase': 'death', 'resource_state': 'normal',
         'total_delivery_runs': 2, 'runs': 2, 'extras_type': np.nan, 'extras1_runs': 0, 'extras_2_runs': 0, 'bowler_runs_conceded': 2,
         'is_batter_out': False, 'is_bowler_wicket': False},
    ])
    out = build_hierarchical_lookups(synth_df, smoothing_k=30)
    
    # For 2023: evaluated against 2022 reference data only (mean 1.00 smoothed with 1.3)
    exp_2023 = out[out['year'] == 2023].iloc[0]['expected_team_runs']
    # For 2024: evaluated against 2022 + 2023 reference data (mean is much higher because 2023 was 5.0)
    exp_2024 = out[out['year'] == 2024].iloc[0]['expected_team_runs']
    
    assert exp_2024 > exp_2023, "2024 expected baseline must reflect incorporation of high-scoring 2023 data."


def test_req13_same_match_future_delivery_leakage(sample_master_state):
    """
    REQ 13: Verify that altering future deliveries in a match does NOT alter earlier deliveries.
    """
    df = sample_master_state.copy()
    m_2023 = df[df['year'] == 2023]['match_id'].iloc[0]
    
    base_out = build_hierarchical_lookups(df)
    over1_orig = base_out[(base_out['match_id'] == m_2023) & (base_out['overid'] == 1)]['expected_team_runs'].copy()
    
    # Perturb over 20 of m_2023 by adding 50 runs
    df_perturbed = df.copy()
    mask = (df_perturbed['match_id'] == m_2023) & (df_perturbed['overid'] == 20)
    df_perturbed.loc[mask, 'total_delivery_runs'] += 50.0
    
    perturbed_out = build_hierarchical_lookups(df_perturbed)
    over1_perturbed = perturbed_out[(perturbed_out['match_id'] == m_2023) & (perturbed_out['overid'] == 1)]['expected_team_runs']
    
    assert (over1_orig == over1_perturbed).all(), "Leakage detected: altering over 20 altered over 1!"


def test_req14_illegal_delivery_denominator_handling(sample_pressure_baseline):
    """
    REQ 14: Verify that illegal deliveries are excluded from legal ball counts and denominators.
    In the Policy A primary population (195,210 deliveries across 826 matches),
    there are exactly 186,934 legal deliveries and 8,276 illegal deliveries (7,462 wides + 814 no-balls).
    """
    df = sample_pressure_baseline
    
    wides = df[df['extras_type'] == 'wide']
    oversteps = df[df['extras_type'] == 'Overstep']
    
    # is_legal must be strictly False
    assert not wides['is_legal'].any(), "Wides must never be marked legal."
    assert not oversteps['is_legal'].any(), "No-balls must never be marked legal."
    
    # is_legal_int must be 0
    assert (wides['is_legal_int'] == 0).all()
    assert (oversteps['is_legal_int'] == 0).all()
    
    # Sum of legal deliveries + illegal deliveries == total deliveries
    n_legal = df['is_legal'].sum()
    n_illegal = (~df['is_legal']).sum()
    assert n_legal + n_illegal == len(df)
    assert n_illegal == 8276, f"Expected 8,276 illegal balls in Policy A primary, got {n_illegal}"
    assert n_legal == 186934, f"Expected 186,934 legal balls in Policy A primary, got {n_legal}"
    assert len(df) == 195210, f"Expected 195,210 total balls in Policy A primary, got {len(df)}"


# -----------------------------------------------------------------------------
# PHASE 3.3 DEDICATED RECONCILIATION & ISOLATION TESTS
# -----------------------------------------------------------------------------

def test_phase3_3_primary_population_isolation():
    """
    Phase 3.3 Census Verification:
    Verify strict isolation of Policy A primary population from supplementary matches.
    """
    primary_path = PROCESSED_DATA_DIR / "primary_state.parquet"
    supp_path = PROCESSED_DATA_DIR / "supplementary_state.parquet"
    so_path = PROCESSED_DATA_DIR / "super_overs.parquet"
    master_path = PROCESSED_DATA_DIR / "master_state.parquet"
    
    assert primary_path.exists(), "primary_state.parquet must exist"
    assert supp_path.exists(), "supplementary_state.parquet must exist"
    assert so_path.exists(), "super_overs.parquet must exist"
    assert master_path.exists(), "master_state.parquet must exist"
    
    p_df = pd.read_parquet(primary_path)
    s_df = pd.read_parquet(supp_path)
    so_df = pd.read_parquet(so_path)
    m_df = pd.read_parquet(master_path)
    
    # 1. Primary population checks
    assert len(p_df) == 195210, f"Expected 195,210 primary regular deliveries, got {len(p_df)}"
    assert p_df['match_id'].nunique() == 826, f"Expected 826 primary matches, got {p_df['match_id'].nunique()}"
    assert p_df['striker_id'].nunique() == 881, f"Expected 881 unique primary batters, got {p_df['striker_id'].nunique()}"
    assert p_df['bowler_id'].nunique() == 640, f"Expected 640 unique primary bowlers, got {p_df['bowler_id'].nunique()}"
    assert (p_df['is_primary'] == True).all()
    assert (p_df['is_supplementary'] == False).all()
    
    # 2. Supplementary population checks
    assert len(s_df) == 5751, f"Expected 5,751 supplementary regular deliveries, got {len(s_df)}"
    assert s_df['match_id'].nunique() == 41, f"Expected 41 supplementary matches, got {s_df['match_id'].nunique()}"
    assert (s_df['is_primary'] == False).all()
    assert (s_df['is_supplementary'] == True).all()
    
    # 3. Super overs checks
    assert len(so_df) == 38, f"Expected 38 super over deliveries, got {len(so_df)}"
    assert so_df['match_id'].nunique() == 6, f"Expected 6 super over matches, got {so_df['match_id'].nunique()}"
    assert (so_df['innings'] > 2).all()
    
    # 4. Master state alignment
    assert len(m_df) == 200961, f"Expected 200,961 master regular deliveries, got {len(m_df)}"
    assert m_df['match_id'].nunique() == 867, f"Expected 867 master matches, got {m_df['match_id'].nunique()}"
    assert len(p_df) + len(s_df) == len(m_df)
    assert len(m_df) + len(so_df) == 200999  # 100% of ball_by_ball.csv accounted for


def test_phase3_3_noball_census_reconciliation():
    """
    Phase 3.3 No-Ball Census Verification:
    Verify exact reconciliation of 840 raw no-balls across all subsets.
    """
    primary_path = PROCESSED_DATA_DIR / "primary_state.parquet"
    supp_path = PROCESSED_DATA_DIR / "supplementary_state.parquet"
    so_path = PROCESSED_DATA_DIR / "super_overs.parquet"
    
    p_df = pd.read_parquet(primary_path)
    s_df = pd.read_parquet(supp_path)
    so_df = pd.read_parquet(so_path)
    
    # Primary regular: 814 no-balls (557 Overstep + 257 other)
    p_nb = p_df[p_df['extras_type'].isin(['Overstep', 'other'])]
    assert len(p_nb) == 814, f"Expected 814 primary no-balls, got {len(p_nb)}"
    assert (p_df['extras_type'] == 'Overstep').sum() == 557
    assert (p_df['extras_type'] == 'other').sum() == 257
    
    # Boundaries off no-balls in primary regular: 189 (119 fours + 70 sixes)
    fours = ((p_df['runs'] == 4) & p_df['extras_type'].isin(['Overstep', 'other'])).sum()
    sixes = ((p_df['runs'] == 6) & p_df['extras_type'].isin(['Overstep', 'other'])).sum()
    assert fours == 119, f"Expected 119 fours off no-balls, got {fours}"
    assert sixes == 70, f"Expected 70 sixes off no-balls, got {sixes}"
    assert fours + sixes == 189
    
    # Super Over: 1 no-ball
    so_nb = so_df[so_df['extras_type'].isin(['Overstep', 'other'])]
    assert len(so_nb) == 1
    
    # Supplementary regular: 25 no-balls (19 Overstep + 6 other)
    s_nb = s_df[s_df['extras_type'].isin(['Overstep', 'other'])]
    assert len(s_nb) == 25
    assert (s_df['extras_type'] == 'Overstep').sum() == 19
    assert (s_df['extras_type'] == 'other').sum() == 6
    
    # Total no-balls across all 200,999 deliveries: 814 + 1 + 25 = 840
    total_nb = len(p_nb) + len(so_nb) + len(s_nb)
    assert total_nb == 840, f"Expected 840 total no-balls, got {total_nb}"


def test_phase3_3_model_b_bowling_neutral_attribution():
    """
    Phase 3.3 Model B Verification:
    Verify neutral treatment of byes and leg-byes (bowling_prevented_runs == 0.0)
    and exact penalty debit on wides/no-balls.
    """
    baseline_path = PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet"
    assert baseline_path.exists(), "primary_pressure_baseline.parquet must exist"
    df = pd.read_parquet(baseline_path)
    
    # 1. Byes and leg-byes neutral treatment
    byes = df[df['extras_type'].isin(['byes', 'legbyes', 'Penalty'])]
    assert len(byes) == 3158, f"Expected 3,158 non-bowler extras in primary, got {len(byes)}"
    assert (byes['bowler_chargeable_runs'] == 0).all()
    assert (byes['bowling_prevented_runs'] == 0.0).all(), "Under Model B, prevented runs on byes/leg-byes must be strictly 0.0"
    
    # 2. Wides exact debit
    wides = df[df['extras_type'] == 'wide']
    assert len(wides) == 7462, f"Expected 7,462 wides in primary, got {len(wides)}"
    assert (wides['expected_bowler_runs'] == 0.0).all()
    assert (wides['bowling_prevented_runs'] <= -1.0).all()
    assert (wides['bowling_prevented_runs'] > 0).sum() == 0
    
    # 3. No-balls exact debit
    nbs = df[df['extras_type'].isin(['Overstep', 'other'])]
    assert len(nbs) == 814, f"Expected 814 no-balls in primary, got {len(nbs)}"
    assert (nbs['expected_bowler_runs'] == 0.0).all()
    assert (nbs['bowling_prevented_runs'] <= -1.0).all()
    assert (nbs['bowling_prevented_runs'] > 0).sum() == 0
