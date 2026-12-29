"""
crpi_v38/src/validation.py
Validation Suite for CRPI v3.8: Temporal Backtesting, Parameter Sensitivity, and Match-Level Bootstrap.
Cricket Pressure Reliability Intelligence (CRPI v3.8) - Rajasthan Royals SupeRR Selector S2.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
import logging

from .config import (
    DEFAULT_WEIGHTS,
    SENSITIVITY_WEIGHTS_GRID,
    PRESSURE_SENSITIVITY_THRESHOLDS,
    SMOOTHING_K_GRID,
    RANDOM_SEED,
)
from .crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from .pressure_engine import normalize_pressure_expanding, build_hierarchical_lookups
from .stat_utils import safe_spearman, safe_bootstrap_interval, top_k_player_ids

logger = logging.getLogger(__name__)


def run_temporal_backtest(
    df: pd.DataFrame,
    allow_legacy_contaminated_reproduction: bool = False,
) -> Dict[str, Any]:
    """
    Legacy Pre-Processed Dataframe Temporal Backtest (CONTAMINATED FOR CAUSAL OOT USE).

    Disabled by default under P7-R11 because slicing precomputed dataframes (carrying full-window
    2022–2026 tactical roles & baselines) leaks future classifications into early periods.
    Pass `allow_legacy_contaminated_reproduction=True` explicitly to reproduce historical
    Phase 4 outputs, or call `run_causal_temporal_backtest(primary_state_df)` for strict causal execution.
    """
    if not allow_legacy_contaminated_reproduction:
        raise RuntimeError(
            "LEGACY CONTAMINATED TEMPORAL PATH BLOCKED (P7-R11): run_temporal_backtest() slices "
            "precomputed dataframes without chronological state refitting. Call run_causal_temporal_backtest(raw_state_df) "
            "or explicitly opt in with allow_legacy_contaminated_reproduction=True."
        )

    logger.warning(
        "LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE: running legacy run_temporal_backtest() "
        "on precomputed dataframe slice."
    )

    df_early = df[df['year'] <= 2024].copy()
    df_late = df[df['year'] >= 2025].copy()

    # Calculate for early period
    bat_early = calculate_batting_crpi(df_early, min_balls_qualify=50, min_matches_qualify=5)
    bowl_early = calculate_bowling_crpi(df_early, min_balls_qualify=50, min_matches_qualify=5)

    # Calculate for late period
    bat_late = calculate_batting_crpi(df_late, min_balls_qualify=30, min_matches_qualify=3)
    bowl_late = calculate_bowling_crpi(df_late, min_balls_qualify=30, min_matches_qualify=3)

    # Correlate overlapping players
    bat_merged = bat_early[['player_id', 'crpi_final']].merge(
        bat_late[['player_id', 'crpi_final']], on='player_id', suffixes=('_early', '_late')
    )
    bowl_merged = bowl_early[['player_id', 'crpi_final']].merge(
        bowl_late[['player_id', 'crpi_final']], on='player_id', suffixes=('_early', '_late')
    )

    from .stat_utils import safe_spearman, safe_kendall

    sp_b = safe_spearman(bat_merged['crpi_final_early'], bat_merged['crpi_final_late'])
    kd_b = safe_kendall(bat_merged['crpi_final_early'], bat_merged['crpi_final_late'])
    sp_w = safe_spearman(bowl_merged['crpi_final_early'], bowl_merged['crpi_final_late'])
    kd_w = safe_kendall(bowl_merged['crpi_final_early'], bowl_merged['crpi_final_late'])

    results = {
        'provenance_classification': 'LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE',
        'evaluation_type': 'CONTAMINATED_LEGACY_RANK_STABILITY',
        'batting': {
            'n_overlapping': len(bat_merged),
            'spearman_rho': sp_b['rho'],
            'spearman_p': sp_b['p_value'],
            'spearman_status': sp_b['status'],
            'kendall_tau': kd_b['tau'],
            'kendall_status': kd_b['status'],
        },
        'bowling': {
            'n_overlapping': len(bowl_merged),
            'spearman_rho': sp_w['rho'],
            'spearman_p': sp_w['p_value'],
            'spearman_status': sp_w['status'],
            'kendall_tau': kd_w['tau'],
            'kendall_status': kd_w['status'],
        },
    }
    return results


def run_causal_temporal_backtest(
    raw_state_df: pd.DataFrame,
    early_cutoff: int = 2024,
    use_tier_multiplier: bool = False,
) -> Dict[str, Any]:
    """
    Strictly Causal Chronological Historical Rank-Stability Evaluation (P7-R11 closure).
    Strips precomputed roles/baselines, fits historical state at year <= early_cutoff, and transforms
    evaluation windows exclusively using that frozen historical state.
    """
    from .chronological_engine import run_causal_temporal_rank_stability

    df_stab = run_causal_temporal_rank_stability(
        raw_state_df=raw_state_df,
        early_cutoff=early_cutoff,
        use_tier_multiplier=use_tier_multiplier,
    )
    comb_bat = df_stab[(df_stab['window'] == '2025–2026 Combined Late') & (df_stab['discipline'] == 'Batting')].iloc[0]
    comb_bowl = df_stab[(df_stab['window'] == '2025–2026 Combined Late') & (df_stab['discipline'] == 'Bowling')].iloc[0]
    return {
        'provenance_classification': 'CAUSAL_CHRONOLOGICAL_STATE_FIT',
        'evaluation_type': 'CAUSAL_TEMPORAL_RANK_STABILITY',
        'cutoff_year': int(early_cutoff),
        'batting': {
            'n_overlapping': int(comb_bat['common_qualified_n']),
            'spearman_rho': float(comb_bat['spearman_rho']),
            'spearman_p': float(comb_bat['spearman_p']),
            'spearman_status': str(comb_bat['spearman_status']),
            'kendall_tau': float(comb_bat['kendall_tau']),
            'kendall_status': str(comb_bat['kendall_status']),
        },
        'bowling': {
            'n_overlapping': int(comb_bowl['common_qualified_n']),
            'spearman_rho': float(comb_bowl['spearman_rho']),
            'spearman_p': float(comb_bowl['spearman_p']),
            'spearman_status': str(comb_bowl['spearman_status']),
            'kendall_tau': float(comb_bowl['kendall_tau']),
            'kendall_status': str(comb_bowl['kendall_status']),
        },
        'windows': df_stab.to_dict('records'),
    }


def run_sensitivity_grid(
    base_df: pd.DataFrame,
    base_batters: pd.DataFrame,
    base_bowlers: pd.DataFrame
) -> pd.DataFrame:
    """
    Run comprehensive sensitivity grid:
    1. Pressure threshold variations: [65%, 70%, 75%, 80%]
    2. Lookup smoothing variations: k in [15, 30, 60]
    3. Weight variations: [60/20/20, 50/25/25, 70/15/15, 55/30/15]
    4. Emerging exclusion: with vs without emerging competitions
    5. 2022 Burn-in exclusion: evaluated on 2023-2026 only
    """
    logger.info("Running Parameter Sensitivity Grid...")
    records = []

    base_q_bat_df = base_batters[base_batters['is_qualified']].copy()
    base_q_bowl_df = base_bowlers[base_bowlers['is_qualified']].copy()

    def _sens_stats(b_var_df: pd.DataFrame, w_var_df: pd.DataFrame):
        b_m = base_q_bat_df.merge(b_var_df[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
        w_m = base_q_bowl_df.merge(w_var_df[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
        b_sp = safe_spearman(b_m['crpi_final_base'], b_m['crpi_final_var'], min_samples=3)
        w_sp = safe_spearman(w_m['crpi_final_base'], w_m['crpi_final_var'], min_samples=3)
        vq_b = b_var_df[b_var_df['is_qualified']].copy()
        vq_w = w_var_df[w_var_df['is_qualified']].copy()
        b_ov = (
            len(top_k_player_ids(base_q_bat_df, 'crpi_final', k=10).intersection(top_k_player_ids(vq_b, 'crpi_final', k=10)))
            if len(base_q_bat_df) >= 10 and len(vq_b) >= 10
            else np.nan
        )
        w_ov = (
            len(top_k_player_ids(base_q_bowl_df, 'crpi_final', k=10).intersection(top_k_player_ids(vq_w, 'crpi_final', k=10)))
            if len(base_q_bowl_df) >= 10 and len(vq_w) >= 10
            else np.nan
        )
        return b_sp, w_sp, b_ov, w_ov

    # 1. Weight variations
    for idx, w in enumerate(SENSITIVITY_WEIGHTS_GRID):
        w_label = f"Weights: {int(w['impact']*100)}/{int(w['resilience']*100)}/{int(w['repeatability_mad']*100)}"
        bat_var = calculate_batting_crpi(base_df, weights=w)
        bowl_var = calculate_bowling_crpi(base_df, weights=w)
        b_sp, w_sp, b_ov, w_ov = _sens_stats(bat_var, bowl_var)

        records.append({
            'experiment_type': 'Weight Variation',
            'parameter_name': 'Component Weights',
            'parameter_value': w_label,
            'batting_spearman_rho': b_sp['rho'],
            'batting_spearman_status': b_sp['status'],
            'bowling_spearman_rho': w_sp['rho'],
            'bowling_spearman_status': w_sp['status'],
            'batting_top10_overlap': b_ov,
            'bowling_top10_overlap': w_ov,
        })

    # 2. Pressure Threshold Variations
    for thresh in PRESSURE_SENSITIVITY_THRESHOLDS:
        if thresh == 70.0:
            continue
        p_label = f"Pressure Threshold: {thresh}%"
        df_thresh = normalize_pressure_expanding(base_df, threshold=thresh)
        bat_var = calculate_batting_crpi(df_thresh)
        bowl_var = calculate_bowling_crpi(df_thresh)
        b_sp, w_sp, b_ov, w_ov = _sens_stats(bat_var, bowl_var)

        records.append({
            'experiment_type': 'Pressure Threshold',
            'parameter_name': 'Percentile Cutoff',
            'parameter_value': p_label,
            'batting_spearman_rho': b_sp['rho'],
            'batting_spearman_status': b_sp['status'],
            'bowling_spearman_rho': w_sp['rho'],
            'bowling_spearman_status': w_sp['status'],
            'batting_top10_overlap': b_ov,
            'bowling_top10_overlap': w_ov,
        })

    # 3. Lookup Smoothing Parameter k
    for k in SMOOTHING_K_GRID:
        if k == 30:
            continue
        k_label = f"Lookup Smoothing k={k}"
        df_k = build_hierarchical_lookups(base_df, smoothing_k=k)
        bat_var = calculate_batting_crpi(df_k)
        bowl_var = calculate_bowling_crpi(df_k)
        b_sp, w_sp, b_ov, w_ov = _sens_stats(bat_var, bowl_var)

        records.append({
            'experiment_type': 'Lookup Smoothing',
            'parameter_name': 'k Deliveries',
            'parameter_value': k_label,
            'batting_spearman_rho': b_sp['rho'],
            'batting_spearman_status': b_sp['status'],
            'bowling_spearman_rho': w_sp['rho'],
            'bowling_spearman_status': w_sp['status'],
            'batting_top10_overlap': b_ov,
            'bowling_top10_overlap': w_ov,
        })

    # 4. Emerging Competition Exclusion
    df_no_emerging = base_df[base_df['comp_tier'] != 'Emerging'].copy()
    bat_no_em = calculate_batting_crpi(df_no_emerging)
    bowl_no_em = calculate_bowling_crpi(df_no_emerging)
    b_sp, w_sp, b_ov, w_ov = _sens_stats(bat_no_em, bowl_no_em)

    records.append({
        'experiment_type': 'Tournament Scope',
        'parameter_name': 'Emerging Included',
        'parameter_value': 'Excluded (IPL + T20I Only)',
        'batting_spearman_rho': b_sp['rho'],
        'batting_spearman_status': b_sp['status'],
        'bowling_spearman_rho': w_sp['rho'],
        'bowling_spearman_status': w_sp['status'],
        'batting_top10_overlap': b_ov,
        'bowling_top10_overlap': w_ov,
    })

    # 5. 2022 Burn-in Exclusion from Evaluation
    df_post_burnin = base_df[base_df['year'] > 2022].copy()
    bat_post = calculate_batting_crpi(df_post_burnin, min_balls_qualify=80, min_matches_qualify=7)
    bowl_post = calculate_bowling_crpi(df_post_burnin, min_balls_qualify=80, min_matches_qualify=7)
    b_sp, w_sp, b_ov, w_ov = _sens_stats(bat_post, bowl_post)

    records.append({
        'experiment_type': 'Chronology',
        'parameter_name': 'Burn-in 2022 Scope',
        'parameter_value': 'Excluded (2023-2026 Performance Only)',
        'batting_spearman_rho': b_sp['rho'],
        'batting_spearman_status': b_sp['status'],
        'bowling_spearman_rho': w_sp['rho'],
        'bowling_spearman_status': w_sp['status'],
        'batting_top10_overlap': b_ov,
        'bowling_top10_overlap': w_ov,
    })
    
    return pd.DataFrame(records)


def run_match_level_bootstrap(
    df: pd.DataFrame,
    base_batters: pd.DataFrame,
    base_bowlers: pd.DataFrame,
    n_iterations: int = 100
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Perform match-level block bootstrap (sampling matches with replacement)
    to estimate rank stability, standard error, and 90% confidence intervals.
    """
    logger.info(f"Running Match-Level Bootstrap ({n_iterations} iterations)...")
    np.random.seed(RANDOM_SEED)
    
    unique_matches = df['match_id'].unique()
    n_matches = len(unique_matches)
    
    top10_bat_ids = base_batters[base_batters['is_qualified']].head(10)['player_id'].tolist()
    top10_bowl_ids = base_bowlers[base_bowlers['is_qualified']].head(10)['player_id'].tolist()
    
    bat_rank_samples = {pid: [] for pid in top10_bat_ids}
    bowl_rank_samples = {pid: [] for pid in top10_bowl_ids}
    
    # Pre-index deliveries by match_id for fast bootstrapping
    match_dict = {mid: g for mid, g in df.groupby('match_id')}
    
    for i in range(n_iterations):
        sampled_mids = np.random.choice(unique_matches, size=n_matches, replace=True)
        # Assemble bootstrap dataframe
        boot_df = pd.concat([match_dict[mid] for mid in sampled_mids], ignore_index=True)
        
        # Calculate rankings
        b_res = calculate_batting_crpi(boot_df, min_balls_qualify=80, min_matches_qualify=7)
        w_res = calculate_bowling_crpi(boot_df, min_balls_qualify=80, min_matches_qualify=7)
        
        # Extract ranks for top 10
        b_qual = b_res[b_res['is_qualified']].reset_index(drop=True)
        b_qual['rank'] = range(1, len(b_qual) + 1)
        b_rank_map = dict(zip(b_qual['player_id'], b_qual['rank']))
        
        w_qual = w_res[w_res['is_qualified']].reset_index(drop=True)
        w_qual['rank'] = range(1, len(w_qual) + 1)
        w_rank_map = dict(zip(w_qual['player_id'], w_qual['rank']))
        
        for pid in top10_bat_ids:
            bat_rank_samples[pid].append(b_rank_map.get(pid, len(b_qual) + 1))
            
        for pid in top10_bowl_ids:
            bowl_rank_samples[pid].append(w_rank_map.get(pid, len(w_qual) + 1))
            
    min_ci_reps = min(20, max(1, n_iterations)) if n_iterations < 20 else 20
    # Compile bootstrap statistics
    bat_boot_records = []
    for pid in top10_bat_ids:
        ranks = np.array(bat_rank_samples[pid])
        pname = base_batters[base_batters['player_id'] == pid]['player_name'].iloc[0]
        base_rk = base_batters[base_batters['player_id'] == pid]['qualified_rank'].iloc[0]
        ci90 = safe_bootstrap_interval(ranks, min_valid_reps=min_ci_reps, lower_q=5, upper_q=95)
        bat_boot_records.append({
            'player_id': pid,
            'player_name': pname,
            'base_rank': base_rk,
            'mean_rank': float(np.mean(ranks)),
            'std_rank': float(np.std(ranks)),
            'p05_rank': ci90['low'],
            'p95_rank': ci90['high'],
            'ci_status': ci90['status'],
            'top10_probability': float(np.mean(ranks <= 10))
        })

    bowl_boot_records = []
    for pid in top10_bowl_ids:
        ranks = np.array(bowl_rank_samples[pid])
        pname = base_bowlers[base_bowlers['player_id'] == pid]['player_name'].iloc[0]
        base_rk = base_bowlers[base_bowlers['player_id'] == pid]['qualified_rank'].iloc[0]
        ci90 = safe_bootstrap_interval(ranks, min_valid_reps=min_ci_reps, lower_q=5, upper_q=95)
        bowl_boot_records.append({
            'player_id': pid,
            'player_name': pname,
            'base_rank': base_rk,
            'mean_rank': float(np.mean(ranks)),
            'std_rank': float(np.std(ranks)),
            'p05_rank': ci90['low'],
            'p95_rank': ci90['high'],
            'ci_status': ci90['status'],
            'top10_probability': float(np.mean(ranks <= 10))
        })
        
    return pd.DataFrame(bat_boot_records), pd.DataFrame(bowl_boot_records)
