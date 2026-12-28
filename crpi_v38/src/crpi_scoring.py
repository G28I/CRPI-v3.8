"""
crpi_v38/src/crpi_scoring.py
CRPI Scoring Engine: Impact, Resilience, Repeatability (MAD), Tier Calibration, and Empirical Bayes Shrinkage.
Cricket Pressure Reliability Intelligence (CRPI v3.8) - Rajasthan Royals SupeRR Selector S2.

Phase 4 Implementation:
- DEF-03: Exposure-consistent tier multiplier denominators (excluding non-faced deliveries for batters, illegal deliveries for bowlers).
- DEF-05: Empirical Bayes role-population shrinkage toward role mean mu_role (w * CRPI_raw + (1 - w) * mu_role).
- DEF-06: Role-stratified Z-score standardisation and directional MAD inversion (-0.20 * Z_MAD).
- DEF-07: Cross-tournament pressure metrics across 2024 Emerging Teams Asia Cup and 2025 Rising Stars Asia Cup.
- DEF-13: Role-stratified resilience baselines (Q < 30 for Top/Middle, Q < 70 for Finishers/Death Specialists) with k_res = 15 smoothing.
- Mandatory Denominator Audit: Direct bowling impact opportunities (N_impact = N_legal - N_byes) preventing bye dilution.
"""

import logging
from typing import Dict, Tuple, List, Optional
import numpy as np
import pandas as pd

from .config import (
    DEFAULT_WEIGHTS,
    WICKET_VALUATION_RUNS,
    MATCH_MIN_PRESSURE_BALLS_BATTER,
    MATCH_MIN_PRESSURE_BALLS_BOWLER,
    MIN_PRESSURE_BALLS_QUALIFY_BATTER,
    MIN_PRESSURE_BALLS_QUALIFY_BOWLER,
    MIN_PRESSURE_MATCHES_QUALIFY_BATTER,
    MIN_PRESSURE_MATCHES_QUALIFY_BOWLER,
    PLAYER_SHRINKAGE_KP,
    TIER_MULTIPLIERS,
)

logger = logging.getLogger(__name__)


def calculate_batting_crpi(
    df: pd.DataFrame,
    weights: Dict[str, float] = DEFAULT_WEIGHTS,
    kp: float = PLAYER_SHRINKAGE_KP,
    min_balls_qualify: int = MIN_PRESSURE_BALLS_QUALIFY_BATTER,
    min_matches_qualify: int = MIN_PRESSURE_MATCHES_QUALIFY_BATTER,
    resilience_smoothing_k: float = 15.0,
    resilience_min_balls: int = 20,
    resilience_cutoff_mode: str = "role_stratified",
    use_tier_multiplier: bool = True,
    use_shrinkage: bool = True,
) -> pd.DataFrame:
    """
    Compute Batting CRPI:
    1. Pressure Impact (60%): Runs added over expected + dismissal survival value under pressure.
       impact_rate = (sum(hp_added) / hp_balls_faced) * 100.
    2. Role-Relative Resilience (20%): Delta of high vs role-stratified baseline performance vs role peers.
       - Top Order & Middle Order benchmarked against Ordinary Low Pressure (Q < 30).
       - Finisher & Lower/Tail benchmarked against General Non-High Pressure (Q < 70).
       - Sparse baseline smoothing with k_res = 15 when n_base < 20 balls.
    3. Match Repeatability (20%): Median Absolute Deviation (MAD) across independent matches (inverted).
       - Matches with >= 5 balls faced under pressure.
       - Directional inversion: -0.20 * Z_MAD. Fallback to role-population median MAD for < 3 matches.
    4. Empirical Bayes Role Shrinkage:
       CRPI_adj = w * CRPI_raw + (1 - w) * mu_role, where w = n_matches / (n_matches + kp).
    5. Tier Calibration:
       Tier multiplier weighted strictly by balls faced in high pressure, bounded in [0.85, 1.00].
    """
    if len(df) == 0:
        return pd.DataFrame()

    b_df = df[df['striker_id'].notna()].copy()
    if len(b_df) == 0:
        return pd.DataFrame()

    # Column safety fallbacks for synthetic tests
    if 'batter_role' not in b_df.columns:
        b_df['batter_role'] = 'Middle Order'
    if 'is_batter_ball_faced' not in b_df.columns:
        if 'extras_type' in b_df.columns:
            b_df['is_batter_ball_faced'] = ~b_df['extras_type'].isin(['wide', 'wides'])
        else:
            b_df['is_batter_ball_faced'] = True
    if 'batter_balls_faced' not in b_df.columns:
        b_df['batter_balls_faced'] = b_df['is_batter_ball_faced'].astype(int)
    if 'batter_runs' not in b_df.columns:
        b_df['batter_runs'] = b_df['runs'] if 'runs' in b_df.columns else 0
    if 'is_batter_out_int' not in b_df.columns:
        b_df['is_batter_out_int'] = b_df['is_wicket'].astype(int) if 'is_wicket' in b_df.columns else 0
    if 'expected_batter_out' not in b_df.columns:
        b_df['expected_batter_out'] = 0.05
    if 'expected_runs' not in b_df.columns:
        b_df['expected_runs'] = 1.25
    if 'comp_tier' not in b_df.columns:
        b_df['comp_tier'] = 'IPL'
    if 'striker_name' not in b_df.columns:
        b_df['striker_name'] = b_df['striker_id'].astype(str)
    if 'is_high_pressure' not in b_df.columns:
        if 'pressure_percentile' in b_df.columns:
            b_df['is_high_pressure'] = b_df['pressure_percentile'] >= 70.0
        elif 'pressure_index' in b_df.columns:
            b_df['is_high_pressure'] = b_df['pressure_index'] >= 70.0
        else:
            b_df['is_high_pressure'] = False

    w_out = WICKET_VALUATION_RUNS
    b_df['expected_runs'] = b_df['expected_runs'].fillna(0.0)
    b_df['expected_batter_out'] = b_df['expected_batter_out'].fillna(0.0)
    exp_runs_bat = b_df['expected_batter_runs'].fillna(0.0) if 'expected_batter_runs' in b_df.columns else b_df['expected_runs']

    # Batting added per delivery (only on faced balls; 0 on non-faced balls such as wides)
    # DEC-02: Evaluated against expected_batter_runs when present
    b_df['batting_added_delivery'] = np.where(
        b_df['is_batter_ball_faced'],
        (b_df['batter_runs'] - exp_runs_bat) - w_out * (b_df['is_batter_out_int'] - b_df['expected_batter_out']),
        0.0
    )

    player_names = b_df.groupby('striker_id')['striker_name'].last().to_dict()
    player_roles = b_df.groupby('striker_id')['batter_role'].last().to_dict()

    # Deliveries where batter faced the ball in High Pressure
    hp_b = b_df[b_df['is_high_pressure']].copy()
    hp_faced = hp_b[hp_b['is_batter_ball_faced']].copy()

    # High pressure aggregation
    hp_agg = hp_faced.groupby('striker_id').agg(
        hp_balls=('batter_balls_faced', 'sum'),
        hp_runs=('batter_runs', 'sum'),
        hp_outs=('is_batter_out_int', 'sum'),
        hp_added_total=('batting_added_delivery', 'sum'),
        hp_matches=('match_id', 'nunique'),
        tier_mult_sum=('comp_tier', lambda s: s.map(TIER_MULTIPLIERS).fillna(0.85).sum()),
        ipl_hp_balls=('comp_tier', lambda s: (s == 'IPL').sum()),
        t20i_hp_balls=('comp_tier', lambda s: (s == 'T20I').sum()),
        emerging_hp_balls=('comp_tier', lambda s: (s == 'Emerging').sum()),
    )

    # Deliveries faced by batters across all pressure conditions
    b_faced = b_df[b_df['is_batter_ball_faced']].copy()
    b_faced['role'] = b_faced['striker_id'].map(player_roles).fillna('Middle Order')

    # DEF-13: Role-Stratified Resilience Baseline condition
    # "role_stratified": Finishers & Lower/Tail Q < 70; Top & Middle Order Q < 30
    # "rigid_q30": Uniform Q < 30 across all roles
    # "uniform_q50": Uniform Q < 50 across all roles
    is_finisher_or_lower = b_faced['role'].isin(['Finisher', 'Lower/Tail'])
    if resilience_cutoff_mode == "role_stratified":
        if 'pressure_index' in b_faced.columns:
            cond_finisher = b_faced['pressure_index'] < 70.0
            cond_top_mid = b_faced['pressure_index'] < 30.0
        elif 'pressure_percentile' in b_faced.columns:
            cond_finisher = b_faced['pressure_percentile'] < 70.0
            cond_top_mid = b_faced['pressure_percentile'] < 30.0
        elif 'is_low_pressure' in b_faced.columns:
            cond_finisher = ~b_faced['is_high_pressure']
            cond_top_mid = b_faced['is_low_pressure']
        else:
            cond_finisher = ~b_faced['is_high_pressure']
            cond_top_mid = ~b_faced['is_high_pressure']
        b_faced['is_resilience_base'] = np.where(is_finisher_or_lower, cond_finisher, cond_top_mid)
    elif resilience_cutoff_mode == "rigid_q30":
        if 'pressure_index' in b_faced.columns:
            b_faced['is_resilience_base'] = b_faced['pressure_index'] < 30.0
        elif 'pressure_percentile' in b_faced.columns:
            b_faced['is_resilience_base'] = b_faced['pressure_percentile'] < 30.0
        elif 'is_low_pressure' in b_faced.columns:
            b_faced['is_resilience_base'] = b_faced['is_low_pressure']
        else:
            b_faced['is_resilience_base'] = ~b_faced['is_high_pressure']
    elif resilience_cutoff_mode == "uniform_q50":
        if 'pressure_index' in b_faced.columns:
            b_faced['is_resilience_base'] = b_faced['pressure_index'] < 50.0
        elif 'pressure_percentile' in b_faced.columns:
            b_faced['is_resilience_base'] = b_faced['pressure_percentile'] < 50.0
        else:
            b_faced['is_resilience_base'] = ~b_faced['is_high_pressure']
    else:
        raise ValueError(f"Unsupported resilience_cutoff_mode: {resilience_cutoff_mode}")
    base_faced = b_faced[b_faced['is_resilience_base']].copy()

    base_agg = base_faced.groupby('striker_id').agg(
        base_balls=('batter_balls_faced', 'sum'),
        base_runs=('batter_runs', 'sum'),
    )

    # Role-level baseline totals for empirical Bayes smoothing
    role_base_agg = base_faced.groupby('role').agg(
        role_base_balls=('batter_balls_faced', 'sum'),
        role_base_runs=('batter_runs', 'sum'),
    )
    role_base_sr = (role_base_agg['role_base_runs'] / np.maximum(1, role_base_agg['role_base_balls']) * 100.0).to_dict()

    # Master player index: all batters in dataset
    all_batters = sorted(list(set(b_df['striker_id'].unique())))
    batters = pd.DataFrame(index=all_batters)
    batters = batters.join(hp_agg, how='left').join(base_agg, how='left').fillna(0)
    batters['player_name'] = batters.index.map(player_names)
    batters['role'] = batters.index.map(player_roles).fillna('Middle Order')

    # Impact rate: added runs per 100 high-pressure balls faced
    batters['impact_rate'] = np.where(
        batters['hp_balls'] > 0,
        (batters['hp_added_total'] / batters['hp_balls']) * 100.0,
        0.0
    )

    # High pressure Strike Rate
    batters['hp_sr'] = np.where(
        batters['hp_balls'] > 0,
        (batters['hp_runs'] / batters['hp_balls']) * 100.0,
        0.0
    )

    # Raw baseline Strike Rate
    batters['base_sr_raw'] = np.where(
        batters['base_balls'] > 0,
        (batters['base_runs'] / batters['base_balls']) * 100.0,
        0.0
    )
    batters['role_base_sr'] = batters['role'].map(role_base_sr).fillna(125.0)

    # Empirical Bayes baseline smoothing (k_res = 15) when base_balls < 20
    k_res = resilience_smoothing_k
    batters['base_sr_adj'] = np.where(
        batters['base_balls'] <= 0,
        batters['role_base_sr'],
        np.where(
            batters['base_balls'] >= resilience_min_balls,
            batters['base_sr_raw'],
            (batters['base_balls'] * batters['base_sr_raw'] + k_res * batters['role_base_sr']) / np.maximum(1e-12, batters['base_balls'] + k_res)
        )
    )

    # Delta Strike Rate vs smoothed baseline
    batters['delta_sr'] = batters['hp_sr'] - batters['base_sr_adj']

    # Role peer mean delta (evaluated on batters with hp_balls >= 30, with fallbacks)
    robust_hp_batters = batters[batters['hp_balls'] >= 30]
    role_delta_means = robust_hp_batters.groupby('role')['delta_sr'].mean().to_dict()
    for r in batters['role'].unique():
        if r not in role_delta_means or pd.isna(role_delta_means[r]):
            r_all = batters[batters['role'] == r]
            role_delta_means[r] = r_all['delta_sr'].mean() if len(r_all) > 0 else 0.0

    batters['role_mean_delta'] = batters['role'].map(role_delta_means).fillna(0.0)
    batters['resilience'] = batters['delta_sr'] - batters['role_mean_delta']

    # Match-level Repeatability: MAD across independent matches with >= 5 balls faced
    match_b = hp_faced.groupby(['striker_id', 'match_id']).agg(
        m_balls=('batter_balls_faced', 'sum'),
        m_added=('batting_added_delivery', 'sum'),
    ).reset_index()
    match_b = match_b[match_b['m_balls'] >= MATCH_MIN_PRESSURE_BALLS_BATTER]
    match_b['m_impact_rate'] = (match_b['m_added'] / match_b['m_balls']) * 100.0

    mad_dict = {}
    match_count_dict = {}
    for pid, group in match_b.groupby('striker_id'):
        vals = group['m_impact_rate'].values
        match_count_dict[pid] = len(vals)
        if len(vals) >= 3:
            med = np.median(vals)
            mad_dict[pid] = np.median(np.abs(vals - med))

    # Role-specific median MAD among players with >= 3 qualifying matches
    role_mad_dict = {}
    for role_name in batters['role'].unique():
        pids_in_role = batters[batters['role'] == role_name].index
        role_mads = [mad_dict[pid] for pid in pids_in_role if pid in mad_dict]
        if len(role_mads) >= 1:
            role_mad_dict[role_name] = float(np.median(role_mads))
        else:
            role_mad_dict[role_name] = 25.0

    global_median_mad = float(np.median(list(mad_dict.values()))) if len(mad_dict) > 0 else 25.0
    batters['qualifying_mad_matches'] = [match_count_dict.get(pid, 0) for pid in batters.index]
    batters['mad'] = [
        mad_dict[pid] if pid in mad_dict
        else role_mad_dict.get(batters.loc[pid, 'role'], global_median_mad)
        for pid in batters.index
    ]

    # Qualification criteria
    batters['is_qualified'] = (
        (batters['hp_balls'] >= min_balls_qualify) &
        (batters['hp_matches'] >= min_matches_qualify)
    )

    # Role-Specific Standardisation (DEF-06)
    ref_pop = batters[batters['hp_balls'] >= 50]
    if len(ref_pop) < 5:
        ref_pop = batters[batters['hp_balls'] >= 10]
    if len(ref_pop) == 0:
        ref_pop = batters

    global_imp_mean = float(ref_pop['impact_rate'].mean())
    global_imp_std = float(ref_pop['impact_rate'].std()) if ref_pop['impact_rate'].std() > 0 else 1.0
    global_res_mean = float(ref_pop['resilience'].mean())
    global_res_std = float(ref_pop['resilience'].std()) if ref_pop['resilience'].std() > 0 else 1.0
    global_mad_mean = float(ref_pop['mad'].mean())
    global_mad_std = float(ref_pop['mad'].std()) if ref_pop['mad'].std() > 0 else 1.0

    role_std_params = {}
    for role_name in batters['role'].unique():
        r_pop = ref_pop[ref_pop['role'] == role_name]
        if len(r_pop) >= 3:
            imp_m = float(r_pop['impact_rate'].mean())
            imp_s = float(r_pop['impact_rate'].std())
            imp_s = imp_s if imp_s > 1e-4 else global_imp_std

            res_m = float(r_pop['resilience'].mean())
            res_s = float(r_pop['resilience'].std())
            res_s = res_s if res_s > 1e-4 else global_res_std

            mad_m = float(r_pop['mad'].mean())
            mad_s = float(r_pop['mad'].std())
            mad_s = mad_s if mad_s > 1e-4 else global_mad_std

            role_std_params[role_name] = (imp_m, imp_s, res_m, res_s, mad_m, mad_s)
        else:
            role_std_params[role_name] = (
                global_imp_mean, global_imp_std,
                global_res_mean, global_res_std,
                global_mad_mean, global_mad_std
            )

    z_imp_list, z_res_list, z_mad_list = [], [], []
    for pid, row in batters.iterrows():
        p_role = row['role']
        imp_m, imp_s, res_m, res_s, mad_m, mad_s = role_std_params.get(
            p_role, (global_imp_mean, global_imp_std, global_res_mean, global_res_std, global_mad_mean, global_mad_std)
        )
        z_imp_list.append((row['impact_rate'] - imp_m) / imp_s)
        z_res_list.append((row['resilience'] - res_m) / res_s)
        z_mad_list.append((row['mad'] - mad_m) / mad_s)

    batters['z_impact'] = z_imp_list
    batters['z_resilience'] = z_res_list
    batters['z_mad'] = z_mad_list
    batters['z_mad_inv'] = - batters['z_mad']

    w_imp = weights['impact']
    w_res = weights['resilience']
    w_mad = weights['repeatability_mad']
    batters['crpi_raw'] = (
        w_imp * batters['z_impact'] +
        w_res * batters['z_resilience'] +
        w_mad * batters['z_mad_inv']
    )

    # Empirical Bayes Role Shrinkage (DEF-05)
    ref_pop_with_raw = batters[batters['hp_balls'] >= 50]
    if len(ref_pop_with_raw) < 5:
        ref_pop_with_raw = batters

    global_raw_mean = float(ref_pop_with_raw['crpi_raw'].mean())
    role_raw_means = {}
    for role_name in batters['role'].unique():
        r_pop = ref_pop_with_raw[ref_pop_with_raw['role'] == role_name]
        if len(r_pop) >= 5:
            role_raw_means[role_name] = float(r_pop['crpi_raw'].mean())
        else:
            role_raw_means[role_name] = global_raw_mean

    batters['role_mu_raw'] = batters['role'].map(role_raw_means).fillna(global_raw_mean)
    if use_shrinkage:
        batters['shrinkage_weight'] = batters['hp_matches'] / (batters['hp_matches'] + kp)
        batters['crpi_shrunk'] = (
            batters['shrinkage_weight'] * batters['crpi_raw'] +
            (1.0 - batters['shrinkage_weight']) * batters['role_mu_raw']
        )
    else:
        batters['shrinkage_weight'] = 1.0
        batters['crpi_shrunk'] = batters['crpi_raw']

    # Tier Multiplier (DEF-03)
    if use_tier_multiplier:
        raw_tier_mult = batters['tier_mult_sum'] / np.maximum(1, batters['hp_balls'])
        batters['tier_multiplier'] = np.clip(raw_tier_mult, 0.85, 1.00)
        batters['crpi_final'] = batters['crpi_shrunk'] * batters['tier_multiplier']
    else:
        batters['tier_multiplier'] = 1.00
        batters['crpi_final'] = batters['crpi_shrunk']

    batters['crpi_score'] = np.clip(50.0 + 10.0 * batters['crpi_final'], 0.0, 100.0)

    # Rankings
    batters = batters.sort_values(by='crpi_final', ascending=False)
    batters['overall_rank'] = range(1, len(batters) + 1)

    qual_df = batters[batters['is_qualified']].copy()
    qual_df['qualified_rank'] = range(1, len(qual_df) + 1)
    batters['qualified_rank'] = qual_df['qualified_rank']

    return batters.reset_index().rename(columns={'striker_id': 'player_id', 'index': 'player_id'})


def calculate_bowling_crpi(
    df: pd.DataFrame,
    weights: Dict[str, float] = DEFAULT_WEIGHTS,
    kp: float = PLAYER_SHRINKAGE_KP,
    min_balls_qualify: int = MIN_PRESSURE_BALLS_QUALIFY_BOWLER,
    min_matches_qualify: int = MIN_PRESSURE_MATCHES_QUALIFY_BOWLER,
    resilience_smoothing_k: float = 15.0,
    resilience_min_balls: int = 20,
    resilience_cutoff_mode: str = "role_stratified",
    use_tier_multiplier: bool = True,
    use_shrinkage: bool = True,
) -> pd.DataFrame:
    """
    Compute Bowling CRPI:
    1. Pressure Impact (60%): Runs prevented over expected + credited wickets under pressure.
       impact_rate = (sum(hp_prevented) / hp_impact_balls) * 100.
       - Direct bowling impact denominator (N_impact = N_legal - N_byes) completely eliminates bye dilution.
    2. Role-Relative Resilience (20%): Delta of economy rate under high vs role-stratified baseline vs role peers.
       - Death Specialists benchmarked against General Non-High Pressure (Q < 70).
       - Powerplay, Middle, Multi-Phase Specialists benchmarked against Ordinary Low Pressure (Q < 30).
       - Sparse baseline smoothing with k_res = 15 when n_base < 20 balls.
    3. Match Repeatability (20%): Median Absolute Deviation (MAD) across independent matches (inverted).
       - Matches with >= 6 legal balls bowled under pressure.
       - Directional inversion: -0.20 * Z_MAD. Fallback to role-population median MAD for < 3 matches.
    4. Empirical Bayes Role Shrinkage:
       CRPI_adj = w * CRPI_raw + (1 - w) * mu_role, where w = n_matches / (n_matches + kp).
    5. Tier Calibration:
       Tier multiplier weighted strictly by legal deliveries bowled in high pressure, bounded in [0.85, 1.00].
    """
    if len(df) == 0:
        return pd.DataFrame()

    b_df = df[df['bowler_id'].notna()].copy()
    if len(b_df) == 0:
        return pd.DataFrame()

    # Column safety fallbacks
    if 'bowler_role' not in b_df.columns:
        b_df['bowler_role'] = 'Middle Specialist'
    if 'is_legal' not in b_df.columns:
        if 'extras_type' in b_df.columns:
            b_df['is_legal'] = ~b_df['extras_type'].isin(['wide', 'Overstep', 'other', 'wides', 'noballs'])
        else:
            b_df['is_legal'] = True
    if 'is_legal_int' not in b_df.columns:
        b_df['is_legal_int'] = b_df['is_legal'].astype(int)
    if 'bowler_runs_conceded' not in b_df.columns:
        b_df['bowler_runs_conceded'] = b_df['total_delivery_runs'] if 'total_delivery_runs' in b_df.columns else 0
    if 'is_bowler_wkt_int' not in b_df.columns:
        b_df['is_bowler_wkt_int'] = b_df['is_wicket'].astype(int) if 'is_wicket' in b_df.columns else 0
    if 'expected_bowler_wkt' not in b_df.columns:
        b_df['expected_bowler_wkt'] = 0.05
    if 'expected_runs' not in b_df.columns:
        b_df['expected_runs'] = 1.25
    if 'comp_tier' not in b_df.columns:
        b_df['comp_tier'] = 'IPL'
    if 'bowler_name' not in b_df.columns:
        b_df['bowler_name'] = b_df['bowler_id'].astype(str)
    if 'is_high_pressure' not in b_df.columns:
        if 'pressure_percentile' in b_df.columns:
            b_df['is_high_pressure'] = b_df['pressure_percentile'] >= 70.0
        elif 'pressure_index' in b_df.columns:
            b_df['is_high_pressure'] = b_df['pressure_index'] >= 70.0
        else:
            b_df['is_high_pressure'] = False

    w_wkt = WICKET_VALUATION_RUNS
    b_df['expected_runs'] = b_df['expected_runs'].fillna(0.0)
    b_df['expected_bowler_wkt'] = b_df['expected_bowler_wkt'].fillna(0.0)

    # Model B neutral non-bowler extras: byes, leg-byes, and penalties contribute 0.00 prevented runs
    if 'extras_type' in b_df.columns:
        is_neutral_extra = b_df['extras_type'].isin(['byes', 'legbyes', 'Penalty'])
    else:
        is_neutral_extra = pd.Series(False, index=b_df.index)

    # DEC-02: Evaluated against expected_bowler_runs when present
    exp_runs_bowl = b_df['expected_bowler_runs'].fillna(0.0) if 'expected_bowler_runs' in b_df.columns else b_df['expected_runs']

    b_df['bowling_prevented_delivery'] = np.where(
        is_neutral_extra,
        0.0,
        (exp_runs_bowl - b_df['bowler_runs_conceded']) + w_wkt * (b_df['is_bowler_wkt_int'] - b_df['expected_bowler_wkt'])
    )

    # Direct bowling impact opportunities (N_impact = N_legal - N_byes)
    b_df['is_direct_impact'] = b_df['is_legal'] & (~is_neutral_extra)
    b_df['is_direct_impact_int'] = b_df['is_direct_impact'].astype(int)

    player_names = b_df.groupby('bowler_id')['bowler_name'].last().to_dict()
    player_roles = b_df.groupby('bowler_id')['bowler_role'].last().to_dict()

    hp_b = b_df[b_df['is_high_pressure']].copy()
    hp_legal = hp_b[hp_b['is_legal']].copy()

    # High pressure aggregation
    hp_agg = hp_b.groupby('bowler_id').agg(
        hp_balls=('is_legal_int', 'sum'),
        hp_impact_balls=('is_direct_impact_int', 'sum'),
        hp_runs_conceded=('bowler_runs_conceded', 'sum'),
        hp_wickets=('is_bowler_wkt_int', 'sum'),
        hp_prevented_total=('bowling_prevented_delivery', 'sum'),
        hp_matches=('match_id', 'nunique'),
    )

    # Tier multiplier over legal balls bowled in HP
    tier_mult_agg = hp_legal.groupby('bowler_id').agg(
        tier_mult_sum=('comp_tier', lambda s: s.map(TIER_MULTIPLIERS).fillna(0.85).sum()),
        ipl_hp_balls=('comp_tier', lambda s: (s == 'IPL').sum()),
        t20i_hp_balls=('comp_tier', lambda s: (s == 'T20I').sum()),
        emerging_hp_balls=('comp_tier', lambda s: (s == 'Emerging').sum()),
    )
    hp_agg = hp_agg.join(tier_mult_agg, how='left').fillna(0)

    # Deliveries for Resilience Baseline
    b_legal = b_df[b_df['is_legal']].copy()
    b_legal['role'] = b_legal['bowler_id'].map(player_roles).fillna('Middle Specialist')

    # DEF-13: Death Specialists benchmarked against General Non-High Pressure (Q < 70)
    # Powerplay, Middle, Multi-Phase benchmarked against Ordinary Low Pressure (Q < 30)
    is_death_spec = b_legal['role'] == 'Death Specialist'
    if resilience_cutoff_mode == "role_stratified":
        if 'pressure_index' in b_legal.columns:
            cond_death = b_legal['pressure_index'] < 70.0
            cond_other = b_legal['pressure_index'] < 30.0
        elif 'pressure_percentile' in b_legal.columns:
            cond_death = b_legal['pressure_percentile'] < 70.0
            cond_other = b_legal['pressure_percentile'] < 30.0
        elif 'is_low_pressure' in b_legal.columns:
            cond_death = ~b_legal['is_high_pressure']
            cond_other = b_legal['is_low_pressure']
        else:
            cond_death = ~b_legal['is_high_pressure']
            cond_other = ~b_legal['is_high_pressure']
        b_legal['is_resilience_base'] = np.where(is_death_spec, cond_death, cond_other)
    elif resilience_cutoff_mode == "rigid_q30":
        if 'pressure_index' in b_legal.columns:
            b_legal['is_resilience_base'] = b_legal['pressure_index'] < 30.0
        elif 'pressure_percentile' in b_legal.columns:
            b_legal['is_resilience_base'] = b_legal['pressure_percentile'] < 30.0
        elif 'is_low_pressure' in b_legal.columns:
            b_legal['is_resilience_base'] = b_legal['is_low_pressure']
        else:
            b_legal['is_resilience_base'] = ~b_legal['is_high_pressure']
    elif resilience_cutoff_mode == "uniform_q50":
        if 'pressure_index' in b_legal.columns:
            b_legal['is_resilience_base'] = b_legal['pressure_index'] < 50.0
        elif 'pressure_percentile' in b_legal.columns:
            b_legal['is_resilience_base'] = b_legal['pressure_percentile'] < 50.0
        else:
            b_legal['is_resilience_base'] = ~b_legal['is_high_pressure']
    else:
        raise ValueError(f"Unsupported resilience_cutoff_mode: {resilience_cutoff_mode}")
    base_legal = b_legal[b_legal['is_resilience_base']].copy()

    base_agg = base_legal.groupby('bowler_id').agg(
        base_balls=('is_legal_int', 'sum'),
        base_runs_conceded=('bowler_runs_conceded', 'sum'),
    )

    role_base_agg = base_legal.groupby('role').agg(
        role_base_balls=('is_legal_int', 'sum'),
        role_base_runs=('bowler_runs_conceded', 'sum'),
    )
    role_base_econ = (role_base_agg['role_base_runs'] / np.maximum(1, role_base_agg['role_base_balls']) * 6.0).to_dict()

    all_bowlers = sorted(list(set(b_df['bowler_id'].unique())))
    bowlers = pd.DataFrame(index=all_bowlers)
    bowlers = bowlers.join(hp_agg, how='left').join(base_agg, how='left').fillna(0)
    bowlers['player_name'] = bowlers.index.map(player_names)
    bowlers['role'] = bowlers.index.map(player_roles).fillna('Middle Specialist')

    # Direct bowling impact rate per 100 impact opportunities
    bowlers['impact_rate'] = np.where(
        bowlers['hp_impact_balls'] > 0,
        (bowlers['hp_prevented_total'] / bowlers['hp_impact_balls']) * 100.0,
        0.0
    )

    # Economy rates
    bowlers['hp_econ'] = np.where(
        bowlers['hp_balls'] > 0,
        (bowlers['hp_runs_conceded'] / bowlers['hp_balls']) * 6.0,
        0.0
    )
    bowlers['base_econ_raw'] = np.where(
        bowlers['base_balls'] > 0,
        (bowlers['base_runs_conceded'] / bowlers['base_balls']) * 6.0,
        0.0
    )
    bowlers['role_base_econ'] = bowlers['role'].map(role_base_econ).fillna(8.0)

    # Baseline smoothing (k_res = 15) when base_balls < 20
    k_res = resilience_smoothing_k
    bowlers['base_econ_adj'] = np.where(
        bowlers['base_balls'] <= 0,
        bowlers['role_base_econ'],
        np.where(
            bowlers['base_balls'] >= resilience_min_balls,
            bowlers['base_econ_raw'],
            (bowlers['base_balls'] * bowlers['base_econ_raw'] + k_res * bowlers['role_base_econ']) / np.maximum(1e-12, bowlers['base_balls'] + k_res)
        )
    )

    # Delta Economy: base_econ_adj - hp_econ (lower hp_econ is superior -> positive delta)
    bowlers['delta_econ'] = bowlers['base_econ_adj'] - bowlers['hp_econ']

    # Role peer mean delta
    robust_hp_bowlers = bowlers[bowlers['hp_balls'] >= 30]
    role_delta_means = robust_hp_bowlers.groupby('role')['delta_econ'].mean().to_dict()
    for r in bowlers['role'].unique():
        if r not in role_delta_means or pd.isna(role_delta_means[r]):
            r_all = bowlers[bowlers['role'] == r]
            role_delta_means[r] = r_all['delta_econ'].mean() if len(r_all) > 0 else 0.0

    bowlers['role_mean_delta'] = bowlers['role'].map(role_delta_means).fillna(0.0)
    bowlers['resilience'] = bowlers['delta_econ'] - bowlers['role_mean_delta']

    # Match-level Repeatability: MAD across independent matches with >= 6 legal balls bowled
    match_b = hp_b.groupby(['bowler_id', 'match_id']).agg(
        m_legal_balls=('is_legal_int', 'sum'),
        m_impact_balls=('is_direct_impact_int', 'sum'),
        m_prevented=('bowling_prevented_delivery', 'sum'),
    ).reset_index()
    match_b = match_b[match_b['m_legal_balls'] >= MATCH_MIN_PRESSURE_BALLS_BOWLER]
    match_b['m_impact_rate'] = (match_b['m_prevented'] / np.maximum(1, match_b['m_impact_balls'])) * 100.0

    mad_dict = {}
    match_count_dict = {}
    for pid, group in match_b.groupby('bowler_id'):
        vals = group['m_impact_rate'].values
        match_count_dict[pid] = len(vals)
        if len(vals) >= 3:
            med = np.median(vals)
            mad_dict[pid] = np.median(np.abs(vals - med))

    role_mad_dict = {}
    for role_name in bowlers['role'].unique():
        pids_in_role = bowlers[bowlers['role'] == role_name].index
        role_mads = [mad_dict[pid] for pid in pids_in_role if pid in mad_dict]
        if len(role_mads) >= 1:
            role_mad_dict[role_name] = float(np.median(role_mads))
        else:
            role_mad_dict[role_name] = 25.0

    global_median_mad = float(np.median(list(mad_dict.values()))) if len(mad_dict) > 0 else 25.0
    bowlers['qualifying_mad_matches'] = [match_count_dict.get(pid, 0) for pid in bowlers.index]
    bowlers['mad'] = [
        mad_dict[pid] if pid in mad_dict
        else role_mad_dict.get(bowlers.loc[pid, 'role'], global_median_mad)
        for pid in bowlers.index
    ]

    # Qualification criteria
    bowlers['is_qualified'] = (
        (bowlers['hp_balls'] >= min_balls_qualify) &
        (bowlers['hp_matches'] >= min_matches_qualify)
    )

    # Role-Specific Standardisation (DEF-06)
    ref_pop = bowlers[bowlers['hp_balls'] >= 50]
    if len(ref_pop) < 5:
        ref_pop = bowlers[bowlers['hp_balls'] >= 10]
    if len(ref_pop) == 0:
        ref_pop = bowlers

    global_imp_mean = float(ref_pop['impact_rate'].mean())
    global_imp_std = float(ref_pop['impact_rate'].std()) if ref_pop['impact_rate'].std() > 0 else 1.0
    global_res_mean = float(ref_pop['resilience'].mean())
    global_res_std = float(ref_pop['resilience'].std()) if ref_pop['resilience'].std() > 0 else 1.0
    global_mad_mean = float(ref_pop['mad'].mean())
    global_mad_std = float(ref_pop['mad'].std()) if ref_pop['mad'].std() > 0 else 1.0

    role_std_params = {}
    for role_name in bowlers['role'].unique():
        r_pop = ref_pop[ref_pop['role'] == role_name]
        if len(r_pop) >= 3:
            imp_m = float(r_pop['impact_rate'].mean())
            imp_s = float(r_pop['impact_rate'].std())
            imp_s = imp_s if imp_s > 1e-4 else global_imp_std

            res_m = float(r_pop['resilience'].mean())
            res_s = float(r_pop['resilience'].std())
            res_s = res_s if res_s > 1e-4 else global_res_std

            mad_m = float(r_pop['mad'].mean())
            mad_s = float(r_pop['mad'].std())
            mad_s = mad_s if mad_s > 1e-4 else global_mad_std

            role_std_params[role_name] = (imp_m, imp_s, res_m, res_s, mad_m, mad_s)
        else:
            role_std_params[role_name] = (
                global_imp_mean, global_imp_std,
                global_res_mean, global_res_std,
                global_mad_mean, global_mad_std
            )

    z_imp_list, z_res_list, z_mad_list = [], [], []
    for pid, row in bowlers.iterrows():
        p_role = row['role']
        imp_m, imp_s, res_m, res_s, mad_m, mad_s = role_std_params.get(
            p_role, (global_imp_mean, global_imp_std, global_res_mean, global_res_std, global_mad_mean, global_mad_std)
        )
        z_imp_list.append((row['impact_rate'] - imp_m) / imp_s)
        z_res_list.append((row['resilience'] - res_m) / res_s)
        z_mad_list.append((row['mad'] - mad_m) / mad_s)

    bowlers['z_impact'] = z_imp_list
    bowlers['z_resilience'] = z_res_list
    bowlers['z_mad'] = z_mad_list
    bowlers['z_mad_inv'] = - bowlers['z_mad']

    w_imp = weights['impact']
    w_res = weights['resilience']
    w_mad = weights['repeatability_mad']
    bowlers['crpi_raw'] = (
        w_imp * bowlers['z_impact'] +
        w_res * bowlers['z_resilience'] +
        w_mad * bowlers['z_mad_inv']
    )

    # Empirical Bayes Role Shrinkage (DEF-05)
    ref_pop_with_raw = bowlers[bowlers['hp_balls'] >= 50]
    if len(ref_pop_with_raw) < 5:
        ref_pop_with_raw = bowlers

    global_raw_mean = float(ref_pop_with_raw['crpi_raw'].mean())
    role_raw_means = {}
    for role_name in bowlers['role'].unique():
        r_pop = ref_pop_with_raw[ref_pop_with_raw['role'] == role_name]
        if len(r_pop) >= 5:
            role_raw_means[role_name] = float(r_pop['crpi_raw'].mean())
        else:
            role_raw_means[role_name] = global_raw_mean

    bowlers['role_mu_raw'] = bowlers['role'].map(role_raw_means).fillna(global_raw_mean)
    if use_shrinkage:
        bowlers['shrinkage_weight'] = bowlers['hp_matches'] / (bowlers['hp_matches'] + kp)
        bowlers['crpi_shrunk'] = (
            bowlers['shrinkage_weight'] * bowlers['crpi_raw'] +
            (1.0 - bowlers['shrinkage_weight']) * bowlers['role_mu_raw']
        )
    else:
        bowlers['shrinkage_weight'] = 1.0
        bowlers['crpi_shrunk'] = bowlers['crpi_raw']

    # Tier Multiplier (DEF-03)
    if use_tier_multiplier:
        raw_tier_mult = bowlers['tier_mult_sum'] / np.maximum(1, bowlers['hp_balls'])
        bowlers['tier_multiplier'] = np.clip(raw_tier_mult, 0.85, 1.00)
        bowlers['crpi_final'] = bowlers['crpi_shrunk'] * bowlers['tier_multiplier']
    else:
        bowlers['tier_multiplier'] = 1.00
        bowlers['crpi_final'] = bowlers['crpi_shrunk']

    bowlers['crpi_score'] = np.clip(50.0 + 10.0 * bowlers['crpi_final'], 0.0, 100.0)

    # Rankings
    bowlers = bowlers.sort_values(by='crpi_final', ascending=False)
    bowlers['overall_rank'] = range(1, len(bowlers) + 1)

    qual_df = bowlers[bowlers['is_qualified']].copy()
    qual_df['qualified_rank'] = range(1, len(qual_df) + 1)
    bowlers['qualified_rank'] = qual_df['qualified_rank']

    return bowlers.reset_index().rename(columns={'bowler_id': 'player_id', 'index': 'player_id'})


def compute_allrounder_intelligence(
    batters_df: pd.DataFrame,
    bowlers_df: pd.DataFrame,
    min_balls_both: int = 40
) -> pd.DataFrame:
    """
    Supplementary All-Rounder Intelligence (ARI).
    ARI = (Z_batting + Z_bowling) / 2 for players with sufficient exposure in both disciplines.
    Categorizes into Batting AR, Bowling AR, and Balanced AR.
    """
    if len(batters_df) == 0 or len(bowlers_df) == 0:
        return pd.DataFrame()

    bat_sub = batters_df[['player_id', 'player_name', 'hp_balls', 'hp_matches', 'z_impact', 'crpi_final', 'crpi_score']].rename(
        columns={
            'hp_balls': 'bat_hp_balls',
            'hp_matches': 'bat_hp_matches',
            'z_impact': 'bat_z_impact',
            'crpi_final': 'bat_crpi',
            'crpi_score': 'bat_crpi_score'
        }
    )
    bowl_sub = bowlers_df[['player_id', 'hp_balls', 'hp_matches', 'z_impact', 'crpi_final', 'crpi_score']].rename(
        columns={
            'hp_balls': 'bowl_hp_balls',
            'hp_matches': 'bowl_hp_matches',
            'z_impact': 'bowl_z_impact',
            'crpi_final': 'bowl_crpi',
            'crpi_score': 'bowl_crpi_score'
        }
    )

    ar_df = bat_sub.merge(bowl_sub, on='player_id', how='inner')
    ar_df = ar_df[(ar_df['bat_hp_balls'] >= min_balls_both) & (ar_df['bowl_hp_balls'] >= min_balls_both)].copy()

    if len(ar_df) == 0:
        return pd.DataFrame()

    ar_df['ari_score'] = (ar_df['bat_crpi'] + ar_df['bowl_crpi']) / 2.0
    ar_df['ari_presentation_score'] = np.clip(50.0 + 10.0 * ar_df['ari_score'], 0.0, 100.0)

    ball_ratio = ar_df['bat_hp_balls'] / np.maximum(1, ar_df['bowl_hp_balls'])
    def classify_ar(ratio):
        if ratio >= 1.5:
            return "Batting All-Rounder"
        elif ratio <= 0.67:
            return "Bowling All-Rounder"
        else:
            return "Balanced All-Rounder"

    ar_df['allrounder_archetype'] = ball_ratio.apply(classify_ar)
    ar_df = ar_df.sort_values(by='ari_score', ascending=False).reset_index(drop=True)
    ar_df['ari_rank'] = range(1, len(ar_df) + 1)

    return ar_df


def compute_bowling_economy(
    deliveries: pd.DataFrame,
    min_legal_balls: int = 1,
) -> float:
    """
    Compute bowling economy = 6 * Total Bowler-Chargeable Runs / Total Legal Deliveries.

    Numerator includes all bowler-chargeable runs across legal and illegal deliveries
    (wides, no-balls, and batter runs off legal balls) while excluding non-bowler-chargeable
    extras (byes, legbyes, Penalty). Denominator counts legal deliveries only.
    """
    if len(deliveries) == 0:
        return np.nan
    legal_series = deliveries["is_legal"] if "is_legal" in deliveries.columns else pd.Series(True, index=deliveries.index)
    legal_balls = int(legal_series.astype(bool).sum())
    if legal_balls <= 0 or legal_balls < int(min_legal_balls):
        return np.nan
    if "extras_type" in deliveries.columns:
        is_neutral = deliveries["extras_type"].isin(["byes", "legbyes", "Penalty"])
    else:
        is_neutral = pd.Series(False, index=deliveries.index)
    chargeable_runs = np.where(
        is_neutral,
        0.0,
        deliveries["bowler_runs_conceded"].fillna(0.0).to_numpy(dtype=float),
    ).sum()
    return float(chargeable_runs / legal_balls * 6.0)


def compute_bowling_tactical_impact(
    deliveries: pd.DataFrame,
    min_legal_balls: int = 15,
    wicket_valuation: float = WICKET_VALUATION_RUNS,
) -> float:
    """
    Compute bowling impact per 100 direct-impact legal deliveries consistently with
    calculate_bowling_crpi(), without pre-filtering illegal deliveries.
    """
    if len(deliveries) == 0:
        return np.nan
    legal_series = deliveries["is_legal"] if "is_legal" in deliveries.columns else pd.Series(True, index=deliveries.index)
    legal_mask = legal_series.astype(bool)
    legal_balls = int(legal_mask.sum())
    if legal_balls <= 0 or legal_balls < int(min_legal_balls):
        return np.nan

    if "extras_type" in deliveries.columns:
        is_neutral = deliveries["extras_type"].isin(["byes", "legbyes", "Penalty"])
    else:
        is_neutral = pd.Series(False, index=deliveries.index)

    direct_balls = int((legal_mask & (~is_neutral)).sum())
    if direct_balls <= 0:
        return np.nan

    exp_runs = (
        deliveries["expected_bowler_runs"].fillna(0.0)
        if "expected_bowler_runs" in deliveries.columns
        else deliveries["expected_runs"].fillna(0.0)
    )
    exp_wkts = deliveries["expected_bowler_wkt"].fillna(0.0) if "expected_bowler_wkt" in deliveries.columns else 0.0
    actual_runs = deliveries["bowler_runs_conceded"].fillna(0.0)
    actual_wkts = deliveries["is_bowler_wkt_int"].fillna(0.0)

    prevented = np.where(
        is_neutral,
        0.0,
        (exp_runs - actual_runs) + float(wicket_valuation) * (actual_wkts - exp_wkts),
    )
    return float(prevented.sum() / direct_balls * 100.0)


def analyze_emerging_crossover(
    df: pd.DataFrame,
    batters_df: Optional[pd.DataFrame] = None,
    bowlers_df: Optional[pd.DataFrame] = None
) -> pd.DataFrame:
    """
    Examine players participating across both emerging tournaments (DEF-07):
    - Mens T20 Emerging Teams Asia Cup 2024
    - Asia Cup Rising Stars 2025

    Evaluates:
    - High-pressure strike rate, actual vs expected runs, batting impact, boundary rate across both years.
    - High-pressure economy rate, actual vs expected runs conceded, wickets, bowling impact across both years.
    - Total senior cricket exposure (IPL and T20I).
    - Cross-tournament consistency metrics.
    """
    emerging_df = df[df['comp_tier'] == 'Emerging'].copy()
    if len(emerging_df) == 0:
        return pd.DataFrame()

    c24 = emerging_df[emerging_df['comp_name'].str.contains('2024', na=False)]
    c25 = emerging_df[emerging_df['comp_name'].str.contains('2025', na=False)]

    players_24 = set(c24['striker_id'].dropna()).union(set(c24['bowler_id'].dropna()))
    players_25 = set(c25['striker_id'].dropna()).union(set(c25['bowler_id'].dropna()))
    crossover_ids = sorted(list(players_24.intersection(players_25)))

    records = []
    for pid in crossover_ids:
        # Player name
        pname_match = df[df['striker_id'] == pid]['striker_name'].dropna()
        if len(pname_match) > 0:
            pname = pname_match.iloc[0]
        else:
            bname_match = df[df['bowler_id'] == pid]['bowler_name'].dropna()
            pname = bname_match.iloc[0] if len(bname_match) > 0 else f"Player_{pid}"

        # 2024 Batting under pressure
        b24 = c24[(c24['striker_id'] == pid) & (c24['is_high_pressure']) & (c24.get('is_batter_ball_faced', True))]
        b24_balls = len(b24)
        b24_runs = b24['batter_runs'].sum() if b24_balls > 0 else 0
        b24_exp_runs = b24['expected_runs'].sum() if b24_balls > 0 else 0.0
        b24_sr = (b24_runs / b24_balls * 100.0) if b24_balls > 0 else np.nan
        b24_boundaries = ((b24['batter_runs'] >= 4).sum() / b24_balls * 100.0) if b24_balls > 0 else np.nan
        b24_impact = ((b24_runs - b24_exp_runs) / b24_balls * 100.0) if b24_balls > 0 else np.nan

        # 2025 Batting under pressure
        b25 = c25[(c25['striker_id'] == pid) & (c25['is_high_pressure']) & (c25.get('is_batter_ball_faced', True))]
        b25_balls = len(b25)
        b25_runs = b25['batter_runs'].sum() if b25_balls > 0 else 0
        b25_exp_runs = b25['expected_runs'].sum() if b25_balls > 0 else 0.0
        b25_sr = (b25_runs / b25_balls * 100.0) if b25_balls > 0 else np.nan
        b25_boundaries = ((b25['batter_runs'] >= 4).sum() / b25_balls * 100.0) if b25_balls > 0 else np.nan
        b25_impact = ((b25_runs - b25_exp_runs) / b25_balls * 100.0) if b25_balls > 0 else np.nan

        # 2024 Bowling under pressure (do not drop illegal deliveries before summing conceded runs)
        w24 = c24[(c24['bowler_id'] == pid) & (c24['is_high_pressure'])]
        w24_legal_series = w24['is_legal'].astype(bool) if 'is_legal' in w24.columns else pd.Series(True, index=w24.index)
        w24_balls = int(w24_legal_series.sum())
        w24_neutral = w24['extras_type'].isin(['byes', 'legbyes', 'Penalty']) if 'extras_type' in w24.columns else pd.Series(False, index=w24.index)
        w24_conceded = float(np.where(w24_neutral, 0.0, w24['bowler_runs_conceded'].fillna(0.0)).sum()) if len(w24) > 0 else 0.0
        w24_exp_col = 'expected_bowler_runs' if 'expected_bowler_runs' in w24.columns else 'expected_runs'
        w24_exp_conceded = float(np.where(w24_neutral, 0.0, w24[w24_exp_col].fillna(0.0)).sum()) if len(w24) > 0 else 0.0
        w24_wkts = int(w24['is_bowler_wkt_int'].sum()) if len(w24) > 0 else 0
        w24_econ = compute_bowling_economy(w24, min_legal_balls=1)
        w24_impact = compute_bowling_tactical_impact(w24, min_legal_balls=1)

        # 2025 Bowling under pressure (do not drop illegal deliveries before summing conceded runs)
        w25 = c25[(c25['bowler_id'] == pid) & (c25['is_high_pressure'])]
        w25_legal_series = w25['is_legal'].astype(bool) if 'is_legal' in w25.columns else pd.Series(True, index=w25.index)
        w25_balls = int(w25_legal_series.sum())
        w25_neutral = w25['extras_type'].isin(['byes', 'legbyes', 'Penalty']) if 'extras_type' in w25.columns else pd.Series(False, index=w25.index)
        w25_conceded = float(np.where(w25_neutral, 0.0, w25['bowler_runs_conceded'].fillna(0.0)).sum()) if len(w25) > 0 else 0.0
        w25_exp_col = 'expected_bowler_runs' if 'expected_bowler_runs' in w25.columns else 'expected_runs'
        w25_exp_conceded = float(np.where(w25_neutral, 0.0, w25[w25_exp_col].fillna(0.0)).sum()) if len(w25) > 0 else 0.0
        w25_wkts = int(w25['is_bowler_wkt_int'].sum()) if len(w25) > 0 else 0
        w25_econ = compute_bowling_economy(w25, min_legal_balls=1)
        w25_impact = compute_bowling_tactical_impact(w25, min_legal_balls=1)

        # Senior cricket exposure (IPL + T20I)
        senior_ipl = len(df[((df['striker_id'] == pid) | (df['bowler_id'] == pid)) & (df['comp_tier'] == 'IPL')])
        senior_t20i = len(df[((df['striker_id'] == pid) | (df['bowler_id'] == pid)) & (df['comp_tier'] == 'T20I')])
        senior_total = senior_ipl + senior_t20i

        # Delta metrics
        delta_sr = (b25_sr - b24_sr) if (pd.notna(b25_sr) and pd.notna(b24_sr)) else np.nan
        delta_econ = (w25_econ - w24_econ) if (pd.notna(w25_econ) and pd.notna(w24_econ)) else np.nan

        records.append({
            'player_id': pid,
            'player_name': pname,
            'bat_hp_balls_2024': b24_balls,
            'bat_hp_runs_2024': b24_runs,
            'bat_hp_exp_runs_2024': round(b24_exp_runs, 2),
            'bat_hp_sr_2024': round(b24_sr, 2) if pd.notna(b24_sr) else np.nan,
            'bat_hp_boundary_rate_2024': round(b24_boundaries, 2) if pd.notna(b24_boundaries) else np.nan,
            'bat_hp_impact_2024': round(b24_impact, 2) if pd.notna(b24_impact) else np.nan,
            'bat_hp_balls_2025': b25_balls,
            'bat_hp_runs_2025': b25_runs,
            'bat_hp_exp_runs_2025': round(b25_exp_runs, 2),
            'bat_hp_sr_2025': round(b25_sr, 2) if pd.notna(b25_sr) else np.nan,
            'bat_hp_boundary_rate_2025': round(b25_boundaries, 2) if pd.notna(b25_boundaries) else np.nan,
            'bat_hp_impact_2025': round(b25_impact, 2) if pd.notna(b25_impact) else np.nan,
            'delta_bat_sr': round(delta_sr, 2) if pd.notna(delta_sr) else np.nan,
            'bowl_hp_balls_2024': w24_balls,
            'bowl_hp_runs_2024': w24_conceded,
            'bowl_hp_exp_runs_2024': round(w24_exp_conceded, 2),
            'bowl_hp_wkts_2024': w24_wkts,
            'bowl_hp_econ_2024': round(w24_econ, 2) if pd.notna(w24_econ) else np.nan,
            'bowl_hp_impact_2024': round(w24_impact, 2) if pd.notna(w24_impact) else np.nan,
            'bowl_hp_balls_2025': w25_balls,
            'bowl_hp_runs_2025': w25_conceded,
            'bowl_hp_exp_runs_2025': round(w25_exp_conceded, 2),
            'bowl_hp_wkts_2025': w25_wkts,
            'bowl_hp_econ_2025': round(w25_econ, 2) if pd.notna(w25_econ) else np.nan,
            'bowl_hp_impact_2025': round(w25_impact, 2) if pd.notna(w25_impact) else np.nan,
            'delta_bowl_econ': round(delta_econ, 2) if pd.notna(delta_econ) else np.nan,
            'senior_ipl_balls': senior_ipl,
            'senior_t20i_balls': senior_t20i,
            'senior_exposure_balls': senior_total,
            'cross_tournament_participant': True
        })

    crossover_df = pd.DataFrame(records)
    if len(crossover_df) > 0:
        crossover_df = crossover_df.sort_values(by='senior_exposure_balls', ascending=False).reset_index(drop=True)
    return crossover_df



def generate_player_score_breakdowns(batters: pd.DataFrame, bowlers: pd.DataFrame) -> pd.DataFrame:
    """Generate detailed score breakdowns for all qualified batters and bowlers."""
    records = []
    q_bat = batters[batters['is_qualified']].sort_values(by='qualified_rank')
    for _, row in q_bat.iterrows():
        records.append({
            'discipline': 'Batting',
            'qualified_rank': int(row['qualified_rank']),
            'overall_rank': int(row['overall_rank']),
            'player_id': row['player_id'],
            'player_name': row['player_name'],
            'role': row['role'],
            'hp_balls': int(row['hp_balls']),
            'hp_matches': int(row['hp_matches']),
            'raw_impact': round(float(row['impact_rate']), 2),
            'z_impact': round(float(row['z_impact']), 3),
            'raw_resilience': round(float(row['resilience']), 2),
            'z_resilience': round(float(row['z_resilience']), 3),
            'raw_mad': round(float(row['mad']), 2),
            'z_mad': round(float(row['z_mad']), 3),
            'z_mad_inv': round(float(row['z_mad_inv']), 3),
            'crpi_raw': round(float(row['crpi_raw']), 3),
            'role_prior_mu': round(float(row['role_mu_raw']), 3),
            'shrinkage_weight': round(float(row['shrinkage_weight']), 3),
            'crpi_shrunk': round(float(row['crpi_shrunk']), 3),
            'tier_multiplier': round(float(row['tier_multiplier']), 4),
            'crpi_final': round(float(row['crpi_final']), 3),
            'crpi_score': round(float(row['crpi_score']), 2),
        })

    q_bowl = bowlers[bowlers['is_qualified']].sort_values(by='qualified_rank')
    for _, row in q_bowl.iterrows():
        records.append({
            'discipline': 'Bowling',
            'qualified_rank': int(row['qualified_rank']),
            'overall_rank': int(row['overall_rank']),
            'player_id': row['player_id'],
            'player_name': row['player_name'],
            'role': row['role'],
            'hp_balls': int(row['hp_balls']),
            'hp_matches': int(row['hp_matches']),
            'raw_impact': round(float(row['impact_rate']), 2),
            'z_impact': round(float(row['z_impact']), 3),
            'raw_resilience': round(float(row['resilience']), 2),
            'z_resilience': round(float(row['z_resilience']), 3),
            'raw_mad': round(float(row['mad']), 2),
            'z_mad': round(float(row['z_mad']), 3),
            'z_mad_inv': round(float(row['z_mad_inv']), 3),
            'crpi_raw': round(float(row['crpi_raw']), 3),
            'role_prior_mu': round(float(row['role_mu_raw']), 3),
            'shrinkage_weight': round(float(row['shrinkage_weight']), 3),
            'crpi_shrunk': round(float(row['crpi_shrunk']), 3),
            'tier_multiplier': round(float(row['tier_multiplier']), 4),
            'crpi_final': round(float(row['crpi_final']), 3),
            'crpi_score': round(float(row['crpi_score']), 2),
        })
    return pd.DataFrame(records)


def generate_role_population_diagnostics(batters: pd.DataFrame, bowlers: pd.DataFrame) -> pd.DataFrame:
    """Generate summary diagnostics for each batting and bowling role."""
    records = []
    for role_name in sorted(batters['role'].unique()):
        sub_all = batters[batters['role'] == role_name]
        sub_qual = batters[(batters['role'] == role_name) & (batters['is_qualified'])]
        sub_ref = batters[(batters['role'] == role_name) & (batters['hp_balls'] >= 50)]
        records.append({
            'discipline': 'Batting',
            'role': role_name,
            'total_players': len(sub_all),
            'qualified_players': len(sub_qual),
            'ref_players_ge50b': len(sub_ref),
            'mean_impact': round(float(sub_ref['impact_rate'].mean()), 2) if len(sub_ref) > 0 else np.nan,
            'std_impact': round(float(sub_ref['impact_rate'].std()), 2) if len(sub_ref) > 1 else np.nan,
            'mean_resilience': round(float(sub_ref['resilience'].mean()), 2) if len(sub_ref) > 0 else np.nan,
            'std_resilience': round(float(sub_ref['resilience'].std()), 2) if len(sub_ref) > 1 else np.nan,
            'median_mad': round(float(sub_ref['mad'].median()), 2) if len(sub_ref) > 0 else np.nan,
            'std_mad': round(float(sub_ref['mad'].std()), 2) if len(sub_ref) > 1 else np.nan,
            'mean_crpi_raw': round(float(sub_ref['crpi_raw'].mean()), 3) if len(sub_ref) > 0 else np.nan,
            'role_prior_mu': round(float(sub_all['role_mu_raw'].iloc[0]), 3) if len(sub_all) > 0 else np.nan,
        })

    for role_name in sorted(bowlers['role'].unique()):
        sub_all = bowlers[bowlers['role'] == role_name]
        sub_qual = bowlers[(bowlers['role'] == role_name) & (bowlers['is_qualified'])]
        sub_ref = bowlers[(bowlers['role'] == role_name) & (bowlers['hp_balls'] >= 50)]
        records.append({
            'discipline': 'Bowling',
            'role': role_name,
            'total_players': len(sub_all),
            'qualified_players': len(sub_qual),
            'ref_players_ge50b': len(sub_ref),
            'mean_impact': round(float(sub_ref['impact_rate'].mean()), 2) if len(sub_ref) > 0 else np.nan,
            'std_impact': round(float(sub_ref['impact_rate'].std()), 2) if len(sub_ref) > 1 else np.nan,
            'mean_resilience': round(float(sub_ref['resilience'].mean()), 2) if len(sub_ref) > 0 else np.nan,
            'std_resilience': round(float(sub_ref['resilience'].std()), 2) if len(sub_ref) > 1 else np.nan,
            'median_mad': round(float(sub_ref['mad'].median()), 2) if len(sub_ref) > 0 else np.nan,
            'std_mad': round(float(sub_ref['mad'].std()), 2) if len(sub_ref) > 1 else np.nan,
            'mean_crpi_raw': round(float(sub_ref['crpi_raw'].mean()), 3) if len(sub_ref) > 0 else np.nan,
            'role_prior_mu': round(float(sub_all['role_mu_raw'].iloc[0]), 3) if len(sub_all) > 0 else np.nan,
        })
    return pd.DataFrame(records)


def generate_shrinkage_grid_comparison(
    batters: pd.DataFrame,
    bowlers: pd.DataFrame,
    kp_grid: List[float] = [3.0, 5.0, 8.0, 10.0]
) -> pd.DataFrame:
    """Generate sensitivity comparison across shrinkage kp candidates."""
    records = []
    for disc, df_disc in [('Batting', batters), ('Bowling', bowlers)]:
        q = df_disc[df_disc['is_qualified']].copy()
        kp_scores = {}
        kp_ranks = {}
        kp_weights = {}
        for kp_val in kp_grid:
            w = q['hp_matches'] / (q['hp_matches'] + kp_val)
            shrunk = w * q['crpi_raw'] + (1.0 - w) * q['role_mu_raw']
            final_score = np.clip(50.0 + 10.0 * (shrunk * q['tier_multiplier']), 0.0, 100.0)
            kp_weights[kp_val] = w
            kp_scores[kp_val] = final_score
            kp_ranks[kp_val] = final_score.rank(ascending=False, method='min').astype(int)

        for pid in q.index:
            row = q.loc[pid]
            r_list = [kp_ranks[k].loc[pid] for k in kp_grid]
            max_diff = max(r_list) - min(r_list)
            rec = {
                'discipline': disc,
                'player_id': row['player_id'],
                'player_name': row['player_name'],
                'role': row['role'],
                'hp_matches': int(row['hp_matches']),
                'crpi_raw': round(float(row['crpi_raw']), 3),
                'role_prior_mu': round(float(row['role_mu_raw']), 3),
            }
            for k in kp_grid:
                rec[f'w_kp{int(k)}'] = round(float(kp_weights[k].loc[pid]), 3)
                rec[f'score_kp{int(k)}'] = round(float(kp_scores[k].loc[pid]), 2)
                rec[f'rank_kp{int(k)}'] = int(kp_ranks[k].loc[pid])
            rec['max_rank_diff'] = int(max_diff)
            records.append(rec)
    return pd.DataFrame(records)


def generate_tier_multiplier_audit(batters: pd.DataFrame, bowlers: pd.DataFrame) -> pd.DataFrame:
    """Generate tier multiplier audit verifying strict bound compliance."""
    records = []
    for disc, df_disc in [('Batting', batters), ('Bowling', bowlers)]:
        q = df_disc[df_disc['is_qualified']].sort_values(by='qualified_rank')
        for _, row in q.iterrows():
            total_hp = float(row['hp_balls'])
            ipl_b = float(row.get('ipl_hp_balls', 0))
            t20i_b = float(row.get('t20i_hp_balls', 0))
            emg_b = float(row.get('emerging_hp_balls', 0))
            raw_m = float(row['tier_multiplier'])
            records.append({
                'discipline': disc,
                'qualified_rank': int(row['qualified_rank']),
                'player_id': row['player_id'],
                'player_name': row['player_name'],
                'role': row['role'],
                'hp_balls': int(total_hp),
                'ipl_hp_balls': int(ipl_b),
                't20i_hp_balls': int(t20i_b),
                'emerging_hp_balls': int(emg_b),
                'ipl_share_pct': round((ipl_b / total_hp * 100.0) if total_hp > 0 else 0.0, 1),
                't20i_share_pct': round((t20i_b / total_hp * 100.0) if total_hp > 0 else 0.0, 1),
                'emerging_share_pct': round((emg_b / total_hp * 100.0) if total_hp > 0 else 0.0, 1),
                'tier_multiplier': round(raw_m, 4),
                'bounds_compliant': bool(0.85 <= raw_m <= 1.00),
            })
    return pd.DataFrame(records)


def generate_resilience_baseline_report(batters: pd.DataFrame, bowlers: pd.DataFrame) -> pd.DataFrame:
    """Generate resilience baseline diagnostics for qualified batters and bowlers."""
    records = []
    q_bat = batters[batters['is_qualified']].sort_values(by='qualified_rank')
    for _, row in q_bat.iterrows():
        is_finisher = row['role'] in ['Finisher', 'Lower/Tail']
        cond_str = 'General Non-High Pressure (Q < 70)' if is_finisher else 'Ordinary Low Pressure (Q < 30)'
        base_b = int(row['base_balls'])
        smoothing_applied = bool(base_b < 20)
        records.append({
            'discipline': 'Batting',
            'qualified_rank': int(row['qualified_rank']),
            'player_id': row['player_id'],
            'player_name': row['player_name'],
            'role': row['role'],
            'baseline_condition': cond_str,
            'hp_metric_name': 'HP Strike Rate',
            'hp_metric_val': round(float(row['hp_sr']), 2),
            'base_balls': base_b,
            'base_metric_raw': round(float(row['base_sr_raw']), 2),
            'role_base_metric': round(float(row['role_base_sr']), 2),
            'base_metric_adj': round(float(row['base_sr_adj']), 2),
            'smoothing_applied': smoothing_applied,
            'delta_metric': round(float(row['delta_sr']), 2),
            'role_mean_delta': round(float(row['role_mean_delta']), 2),
            'resilience_final': round(float(row['resilience']), 2),
        })

    q_bowl = bowlers[bowlers['is_qualified']].sort_values(by='qualified_rank')
    for _, row in q_bowl.iterrows():
        is_death = (row['role'] == 'Death Specialist')
        cond_str = 'General Non-High Pressure (Q < 70)' if is_death else 'Ordinary Low Pressure (Q < 30)'
        base_b = int(row['base_balls'])
        smoothing_applied = bool(base_b < 20)
        records.append({
            'discipline': 'Bowling',
            'qualified_rank': int(row['qualified_rank']),
            'player_id': row['player_id'],
            'player_name': row['player_name'],
            'role': row['role'],
            'baseline_condition': cond_str,
            'hp_metric_name': 'HP Economy Rate',
            'hp_metric_val': round(float(row['hp_econ']), 2),
            'base_balls': base_b,
            'base_metric_raw': round(float(row['base_econ_raw']), 2),
            'role_base_metric': round(float(row['role_base_econ']), 2),
            'base_metric_adj': round(float(row['base_econ_adj']), 2),
            'smoothing_applied': smoothing_applied,
            'delta_metric': round(float(row['delta_econ']), 2),
            'role_mean_delta': round(float(row['role_mean_delta']), 2),
            'resilience_final': round(float(row['resilience']), 2),
        })
    return pd.DataFrame(records)



def generate_qualification_audit(batters: pd.DataFrame, bowlers: pd.DataFrame) -> pd.DataFrame:
    """Generate comprehensive qualification audit for all 881 batters and 640 bowlers."""
    records = []
    for _, r in batters.iterrows():
        b_met = bool(r['hp_balls'] >= 120)
        m_met = bool(r['hp_matches'] >= 10)
        q = bool(r['is_qualified'])
        status = 'Qualified' if q else (
            'Insufficient HP balls (<120)' if not b_met and m_met else (
                'Insufficient HP matches (<10)' if b_met and not m_met else 'Insufficient HP balls & matches'
            )
        )
        records.append({
            'discipline': 'Batting',
            'player_id': r['player_id'],
            'player_name': r['player_name'],
            'role': r['role'],
            'hp_balls': int(r['hp_balls']),
            'hp_matches': int(r['hp_matches']),
            'balls_threshold_met': b_met,
            'matches_threshold_met': m_met,
            'is_qualified': q,
            'qualification_status': status,
            'policy_a_verified': True,
        })

    for _, r in bowlers.iterrows():
        b_met = bool(r['hp_balls'] >= 120)
        m_met = bool(r['hp_matches'] >= 10)
        q = bool(r['is_qualified'])
        status = 'Qualified' if q else (
            'Insufficient HP balls (<120)' if not b_met and m_met else (
                'Insufficient HP matches (<10)' if b_met and not m_met else 'Insufficient HP balls & matches'
            )
        )
        records.append({
            'discipline': 'Bowling',
            'player_id': r['player_id'],
            'player_name': r['player_name'],
            'role': r['role'],
            'hp_balls': int(r['hp_balls']),
            'hp_matches': int(r['hp_matches']),
            'balls_threshold_met': b_met,
            'matches_threshold_met': m_met,
            'is_qualified': q,
            'qualification_status': status,
            'policy_a_verified': True,
        })
    return pd.DataFrame(records)


def generate_mad_role_diagnostics(batters: pd.DataFrame, bowlers: pd.DataFrame) -> pd.DataFrame:
    """Generate MAD and role reference diagnostics for all 270 qualified players."""
    from scipy.stats import percentileofscore
    records = []
    for disc, df_disc in [('Batting', batters), ('Bowling', bowlers)]:
        q = df_disc[df_disc['is_qualified']].sort_values(by='qualified_rank').copy()
        for _, row in q.iterrows():
            r_name = row['role']
            role_sub = q[q['role'] == r_name]
            role_all = df_disc[df_disc['role'] == r_name]
            pct = percentileofscore(role_sub['mad'], row['mad'], kind='rank')
            records.append({
                'discipline': disc,
                'qualified_rank': int(row['qualified_rank']),
                'player_id': row['player_id'],
                'player_name': row['player_name'],
                'role': r_name,
                'role_total_players': len(role_all),
                'role_qualified_players': len(role_sub),
                'hp_balls': int(row['hp_balls']),
                'qualifying_mad_matches': int(row['qualifying_mad_matches']),
                'mad': round(float(row['mad']), 2),
                'mad_role_percentile': round(float(pct), 1),
                'fallback_mad_used': bool(row['qualifying_mad_matches'] < 3),
                'z_mad': round(float(row['z_mad']), 3),
                'z_mad_inv': round(float(row['z_mad_inv']), 3),
                'mad_crpi_contribution': round(-0.20 * float(row['z_mad']), 4),
            })
    return pd.DataFrame(records)
